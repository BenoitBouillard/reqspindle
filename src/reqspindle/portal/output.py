"""Generate and safely activate a complete portal under an exclusive lock."""

from base64 import b64decode
from contextlib import ExitStack, contextmanager
from fnmatch import fnmatchcase
from importlib.metadata import version
import os
from pathlib import Path
import shutil
import stat
import tempfile

from jsonschema.exceptions import ValidationError

from ..build_result import VerifiedGeneration
from ..filesystem import open_directory, temporary_root
from ..report import Problem, render_json
from .canonical import json_value, read_json
from .destination import (UnsafeDestination, _exact_lookup, check_bound_name,
                          lock_existing_parent, rename_exclusive)
from .identity import manifest_for_proof
from .inventory import MANIFEST, MAX_TREE_BYTES, InventoryEntry, StageSink
from .media import resource_route
from .stage_verification import verify_staged_inventory
from .stage_writer import PosixStageWriter
from .static import render_status_pages


class RecoveryRequired(RuntimeError):
    """A backup must be retained for manual recovery."""


def _read_receipt(directory, name):
    with directory.file(name) as (opened, info):
        if info.st_nlink != 1 or info.st_size > MAX_TREE_BYTES:
            raise UnsafeDestination("Oversized or hard-linked portal receipt")
        raw = opened.read(info.st_size + 1)
        if len(raw) != info.st_size:
            raise UnsafeDestination("Portal receipt changed while reading")
        return raw


def _admit(directory):
    """Return a verified receipt, or None for a genuinely empty directory."""
    info = os.fstat(directory.descriptor)
    if info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise UnsafeDestination("Existing output is writable by other principals")
    if not directory.names():
        return None
    try:
        manifest = json_value(read_json(_read_receipt(directory, MANIFEST)))
        return verify_staged_inventory(
            directory, _read_receipt(directory, "generation.json"),
            tuple(InventoryEntry(**row) for row in manifest["inventory"]), admit_existing=True,
        )
    except (OSError, Problem, ValueError, TypeError, KeyError, ValidationError, RecursionError) as exc:
        raise UnsafeDestination("Existing output is not a complete supported portal") from exc


def _scratch(path, parent, excluded):
    """Reserve private, same-device storage outside all input roots."""
    device = parent.identity()[0]
    candidates = (temporary_root(), Path("/var/tmp"), Path("/tmp"), *path.parents)
    for candidate in candidates:
        try:
            base = candidate.resolve(strict=True)
            info = base.stat()
            if (any(part.casefold() == ".git" for part in base.parts)
                    or any(base.is_relative_to(root) for root in excluded)
                    or info.st_dev != device
                    or info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
                continue
            return Path(tempfile.mkdtemp(prefix="reqspindle-output-", dir=base))
        except OSError:
            continue
    raise UnsafeDestination("No confined staging location on the destination filesystem")


@contextmanager
def open_output(root, engineering, value, *, protect=None, protected_inputs=(), source_roots=()):
    path = Path(value)
    if not path.is_absolute():
        path = root.path / path
    if root.path == path or root.path.is_relative_to(path):
        raise UnsafeDestination("Destination overlaps the project root")
    if path.is_relative_to(root.path):
        parts = path.relative_to(root.path).parts
        if parts[0] == "reqspindle.yaml" or any(
            all(fnmatchcase(part, pattern) for part, pattern in zip(parts, rule))
            for rule in (engineering.includes if engineering else ())
        ):
            raise UnsafeDestination("Destination overlaps possible engineering inputs")
        selected = Path(*[part.casefold() for part in parts])
        for logical in protected_inputs:
            protected = Path(logical.casefold())
            if selected.is_relative_to(protected) or protected.is_relative_to(selected):
                raise UnsafeDestination("Destination overlaps documents or resources")
    with lock_existing_parent(path) as plan, ExitStack() as stack:
        if protect is not None:
            protect(path, plan)
        for ancestor in plan.ancestors:
            if (ancestor.path.is_relative_to(root.path) and ancestor.path != root.path
                    and ancestor.contains(".git")):
                raise UnsafeDestination("Destination overlaps another Git project")
        parent = plan.anchor
        leaf, *suffix = plan.remaining
        old = receipt = observed = None
        if _exact_lookup(parent, leaf):
            if suffix:
                raise UnsafeDestination("Destination ancestry changed")
            observed = parent.stat(leaf)
            old = stack.enter_context(parent.directory(leaf))
            if old.identity()[0] != parent.identity()[0]:
                raise UnsafeDestination("Output crosses a physical device boundary")
            receipt = _admit(old)
            check_bound_name(parent, leaf, observed)

        scratch_path = _scratch(path, parent, (root.path, *source_roots))
        scratch_parent = stack.enter_context(open_directory(scratch_path.parent))
        scratch = stack.enter_context(scratch_parent.directory(scratch_path.name))
        keep = False
        try:
            os.mkdir("new", 0o700, dir_fd=scratch.descriptor)
            payload = staged = stack.enter_context(scratch.directory("new"))
            for name in suffix:
                os.mkdir(name, 0o700, dir_fd=staged.descriptor)
                staged = stack.enter_context(staged.directory(name))
            writer = PosixStageWriter(staged)
            yield writer
            if not writer.verified:
                return

            plan.recheck()
            check_bound_name(scratch_parent, scratch_path.name, os.fstat(scratch.descriptor))
            check_bound_name(scratch, "new", os.fstat(payload.descriptor))
            if protect is not None:
                protect(path, plan)
            if old is not None:
                if _admit(old) != receipt:
                    raise UnsafeDestination("Existing portal changed during generation")
                check_bound_name(parent, leaf, observed)
                keep = True
                try:
                    rename_exclusive(parent, leaf, scratch, "previous")
                except OSError:
                    keep = scratch.contains("previous")
                    raise
            elif _exact_lookup(parent, leaf):
                raise UnsafeDestination("Output appeared during generation")
            try:
                _exact_lookup(parent, leaf)
                rename_exclusive(scratch, "new", parent, leaf)
            except BaseException:
                if keep:
                    try:
                        plan.recheck()
                        _exact_lookup(parent, leaf)
                        rename_exclusive(scratch, "previous", parent, leaf)
                    except (OSError, ValueError) as exc:
                        raise RecoveryRequired(
                            f"Portal restoration failed. Previous output retained at {scratch_path / 'previous'}"
                        ) from exc
                    keep = False
                raise
            if keep:
                try:
                    with scratch.directory("previous") as backup:
                        if backup.identity() != old.identity() or _admit(backup) != receipt:
                            raise UnsafeDestination("Backup changed")
                    shutil.rmtree("previous", dir_fd=scratch.descriptor)
                except (OSError, Problem, ValueError) as exc:
                    raise RecoveryRequired(
                        f"Portal backup could not be removed safely. Check {scratch_path / 'previous'}"
                    ) from exc
                keep = False
        finally:
            if not keep:
                # The private directory only contains this invocation's unactivated stage.
                check_bound_name(scratch_parent, scratch_path.name, os.fstat(scratch.descriptor))
                shutil.rmtree(scratch_path.name, dir_fd=scratch_parent.descriptor)


def generate(writer, normalized, *, media=None):
    sink = StageSink(writer.write)
    emitted = set()
    for item in normalized["resources"]:
        if item["status"] == "included":
            path = resource_route(item["resource"])
            if path not in emitted:
                sink.write(path, b64decode(item["bytes_base64"], validate=True))
                emitted.add(path)
    render_status_pages(normalized, sink, generator_version=version("reqspindle"), media=media)
    with writer.directory.file("generation.json") as (opened, _):
        proof = opened.read()
    entries = sink.entries()
    verify_staged_inventory(writer.directory, proof, entries, sealed=False)
    writer.seal(render_json(manifest_for_proof(json_value(read_json(proof)), entries)))
    verified = verify_staged_inventory(writer.directory, proof, entries)
    generation = VerifiedGeneration(normalized["mode"], verified.content_fingerprint, verified.manifest_digest,
                                    all(item.get("resource", {}).get("provenance") == "committed_match"
                                        for item in normalized["resources"] if item["status"] == "included"),
                                    all(row["provenance"] == "committed_match"
                                        for row in normalized.get("documents", {}).get("files", ())))
    writer.verified = True
    return generation
