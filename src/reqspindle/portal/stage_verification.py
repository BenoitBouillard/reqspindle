"""Read back staged bytes through pinned directory handles."""

from dataclasses import dataclass
from hashlib import sha256
import os
import stat

from .media import resource_route
from ..filesystem import Directory, unsafe_stat
from ..report import render_json
from .canonical import json_value, read_json
from .identity import manifest_for_proof, validate_proof
from .inventory import MANIFEST, MAX_TREE_BYTES, InventoryEntry, path_parts, verify_inventory
from .projection_verification import verify_projection

_CHUNK = 1024 * 1024


@dataclass(frozen=True)
class VerifiedInventory:
    entries: tuple[InventoryEntry, ...]
    manifest_digest: str
    content_fingerprint: str


def _directory_info(directory):
    if os.name == "nt":
        return directory.path.lstat()
    return os.fstat(directory.descriptor)


def _signature(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _read(directory, name, observed, remaining):
    with directory.file(name) as (stream, opened):
        # On Windows the path and CRT handle views can represent timestamps
        # differently. Compare native identity across views and independently
        # require stability within each view before and after the read.
        if (opened.st_nlink != 1 or observed.st_nlink != 1
                or not os.path.samestat(opened, observed) or opened.st_size != observed.st_size):
            raise ValueError("Staged regular file changed or is hard-linked")
        if opened.st_size > remaining:
            raise ValueError("Staged tree exceeds byte budget")
        digest = sha256()
        size = 0
        while chunk := stream.read(min(_CHUNK, opened.st_size - size + 1)):
            size += len(chunk)
            if size > opened.st_size:
                raise ValueError("Staged file grew during verification")
            digest.update(chunk)
        if (size != opened.st_size or _signature(os.fstat(stream.fileno())) != _signature(opened)
                or _signature(directory.stat(name)) != _signature(observed)):
            raise ValueError("Staged file changed during verification")
    return size, digest.hexdigest()


def verify_staged_inventory(root: Directory, expected_proof: bytes,
                            expected_entries: tuple[InventoryEntry, ...], *, sealed=True,
                            admit_existing=False) -> VerifiedInventory:
    """Check exact staged bytes independently of sink accounting.

    The caller supplies the canonical projection and planned output digests
    before any readback. A changed file and a rehashed manifest cannot establish
    new expected bytes. Reconstruct the staged data projection against the
    proof before releasing the inventory; activation remains a separate gate.
    """
    proof = json_value(read_json(expected_proof))
    validate_proof(proof)
    if render_json(proof) != expected_proof:
        raise ValueError("Expected generation proof is not canonical")
    record = manifest_for_proof(proof, expected_entries)
    manifest_bytes = render_json(record)
    manifest_identity = (len(manifest_bytes), sha256(manifest_bytes).hexdigest())
    indexed = {entry.path: entry for entry in expected_entries}
    authorized_directories = set()
    for entry in expected_entries:
        parts = path_parts(entry.path)
        authorized_directories.update("/".join(parts[:index]) for index in range(1, len(parts)))
    verify_inventory(record["inventory"], expected_entries, authorized_directories)
    for asset in proof["input"]["assets"]:
        entry = indexed.get(asset["path"])
        if entry is None or entry.wire() != asset:
            raise ValueError("Staged asset differs from the generation proof")
    media = {}
    for resource in proof["input"]["resources"]:
        path = resource_route(resource)
        entry = indexed.get(path)
        if entry is None or (entry.size, entry.sha256) != (resource["size"], resource["sha256"]):
            raise ValueError("Raster file differs from its logical resource")
        media[path] = entry
    if set(media) != {path for path in indexed if path.startswith("media/")}:
        raise ValueError("Unexpected raster file")
    root_info = _directory_info(root)
    if unsafe_stat(root_info) or not stat.S_ISDIR(root_info.st_mode):
        raise ValueError("Stage root is not a trusted directory")
    entries = []
    directories = set()
    remaining = MAX_TREE_BYTES
    manifest_seen = False

    def scan(directory, prefix, observed):
        nonlocal remaining, manifest_seen
        if _signature(_directory_info(directory)) != _signature(observed):
            raise ValueError("Staged directory changed before verification")
        for name in sorted(directory.names()):
            path = prefix + name
            path_parts(path)
            info = directory.stat(name)
            if unsafe_stat(info) or info.st_dev != root_info.st_dev:
                raise ValueError("Staged tree contains a redirected entry")
            if admit_existing and (info.st_uid != os.geteuid() or info.st_mode & 0o022):
                raise ValueError("Existing output is writable by other principals")
            if stat.S_ISDIR(info.st_mode):
                if path not in authorized_directories:
                    raise ValueError("Unexpected staged directory")
                directories.add(path)
                with directory.directory(name) as child:
                    scan(child, path + "/", info)
                if _signature(directory.stat(name)) != _signature(info):
                    raise ValueError("Staged directory changed during verification")
            elif stat.S_ISREG(info.st_mode):
                is_manifest = path == MANIFEST
                if is_manifest and not sealed:
                    raise ValueError("Unexpected manifest before verification")
                expected = indexed.get(path)
                if not is_manifest and expected is None:
                    raise ValueError("Unexpected staged file")
                required = manifest_identity if is_manifest else (expected.size, expected.sha256)
                if info.st_size != required[0]:
                    raise ValueError("Staged file length differs from its expected length")
                size, digest = _read(directory, name, info, remaining)
                if (size, digest) != required:
                    raise ValueError("Staged file bytes differ from expected bytes")
                remaining -= size
                if is_manifest:
                    manifest_seen = True
                else:
                    entries.append(InventoryEntry(path, size, digest))
            else:
                raise ValueError("Staged tree contains a special file")
        if _signature(_directory_info(directory)) != _signature(observed):
            raise ValueError("Staged directory changed during verification")

    scan(root, "", root_info)
    if sealed and not manifest_seen:
        raise ValueError("Staged manifest is missing")
    verified = verify_inventory(record["inventory"], entries, directories)
    projection = verify_projection(root, proof, verified)
    if admit_existing:
        from .replacement_layout import expected_paths

        if set(indexed) != expected_paths(proof, projection):
            raise ValueError("Existing inventory differs from the recognized portal layout")
    return VerifiedInventory(verified, manifest_identity[1], record["content_fingerprint"])
