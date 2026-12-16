"""Generate once beneath an exclusively held new or empty destination."""

from base64 import b64decode
from contextlib import ExitStack, contextmanager
from fnmatch import fnmatchcase
from importlib.metadata import version
import os
from pathlib import Path

from ..build_result import VerifiedGeneration
from ..report import render_json
from .canonical import json_value, read_json
from .destination import UnsafeDestination, _exact_lookup, lock_existing_parent
from .identity import manifest_for_proof
from .inventory import StageSink
from .media import resource_route
from .stage_verification import verify_staged_inventory
from .stage_writer import PosixStageWriter
from .static import render_status_pages


@contextmanager
def open_output(root, engineering, value, *, protect=None):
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
    with lock_existing_parent(path) as plan, ExitStack() as stack:
        if protect is not None:
            protect(path, plan)
        current = plan.anchor
        for ancestor in plan.ancestors:
            if (ancestor.path.is_relative_to(root.path) and ancestor.path != root.path
                    and ancestor.contains(".git")):
                raise UnsafeDestination("Destination overlaps another Git project")
        for index, name in enumerate(plan.remaining):
            plan.recheck()
            if index or not _exact_lookup(current, name):
                os.mkdir(name, 0o700, dir_fd=current.descriptor)
            current = stack.enter_context(current.directory(name))
        writer = PosixStageWriter(current)
        yield writer
        if protect is not None:
            plan.recheck()
            protect(path, plan)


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
    return VerifiedGeneration(normalized["mode"], verified.content_fingerprint, verified.manifest_digest,
                              all(item.get("resource", {}).get("provenance") == "committed_match"
                                  for item in normalized["resources"] if item["status"] == "included"),
                              all(row["provenance"] == "committed_match"
                                  for row in normalized.get("documents", {}).get("files", ())))
