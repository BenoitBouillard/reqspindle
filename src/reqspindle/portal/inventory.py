"""Canonical path and byte accounting for the staging and verification interfaces."""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from hashlib import sha256
import re

from ..filesystem import safe_windows_entry
from ..report import render_json

MAX_TREE_BYTES = 1 << 30
MAX_TREE_FILES = 200_000
MAX_PATH_BYTES = 240
MAX_SEGMENT_BYTES = 120
MANIFEST = "manifest.json"
SEGMENT = re.compile(r"[a-z0-9._-]+", re.ASCII)


@dataclass(frozen=True)
class InventoryEntry:
    path: str
    size: int
    sha256: str

    def wire(self) -> dict:
        return {"path": self.path, "size": self.size, "sha256": self.sha256}


def path_parts(path: str) -> tuple[str, ...]:
    parts = tuple(path.split("/"))
    if (len(path) > MAX_PATH_BYTES or
            any(not SEGMENT.fullmatch(part) or len(part) > MAX_SEGMENT_BYTES
                or not safe_windows_entry(part) for part in parts)):
        raise ValueError("Invalid generated path")
    return parts


class StageSink:
    """Charge exact bytes and path ownership before delegating an exclusive write."""

    def __init__(self, write: Callable[[str, bytes], None]):
        self._write = write
        self._entries: dict[str, InventoryEntry] = {}
        self._directories: set[str] = set()
        self._size = 0

    def write(self, path: str, data: bytes):
        if not isinstance(data, bytes):
            raise TypeError("Stage contents must be immutable bytes")
        parts = path_parts(path)
        parents = {"/".join(parts[:index]) for index in range(1, len(parts))}
        if (parts[0] == MANIFEST or path in self._entries or path in self._directories
                or not parents.isdisjoint(self._entries)):
            raise ValueError("Generated path conflicts with an inventoried entry")
        if len(self._entries) >= MAX_TREE_FILES or self._size + len(data) > MAX_TREE_BYTES:
            raise ValueError("Generated file or byte budget exceeded")

        row = InventoryEntry(path, len(data), sha256(data).hexdigest())
        self._write(path, data)
        self._entries[path] = row
        self._directories.update(parents)
        self._size += row.size
        return row

    def entries(self) -> tuple[InventoryEntry, ...]:
        return tuple(self._entries[path] for path in sorted(self._entries))


def content_fingerprint(entries: Iterable[InventoryEntry]) -> str:
    rows = [entry.wire() for entry in sorted(entries, key=lambda row: row.path)]
    return sha256(render_json({"domain": "reqspindle-content-v1", "inventory": rows})).hexdigest()


def verify_inventory(expected: Iterable[Mapping], actual: Iterable[InventoryEntry],
                     directories: Iterable[str]) -> tuple[InventoryEntry, ...]:
    rows = tuple(sorted(actual, key=lambda row: row.path))
    expected_directories: set[str] = set()
    observed_files: set[str] = set()
    for entry in rows:
        parts = path_parts(entry.path)
        if parts[0] == MANIFEST or entry.path in observed_files:
            raise ValueError("Unexpected or duplicate inventoried file")
        observed_files.add(entry.path)
        expected_directories.update("/".join(parts[:index]) for index in range(1, len(parts)))
    if (len(rows) > MAX_TREE_FILES or sum(row.size for row in rows) > MAX_TREE_BYTES
            or not observed_files.isdisjoint(expected_directories)):
        raise ValueError("Generated tree exceeds budget or contains conflicting paths")
    if set(directories) != expected_directories:
        raise ValueError("Generated directory structure differs from inventory")
    if tuple(expected) != tuple(row.wire() for row in rows):
        raise ValueError("Generated file bytes differ from inventory")
    return rows
