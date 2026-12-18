"""Handle-relative POSIX writes into a reserved, initially empty stage."""

from contextlib import ExitStack
import os
import stat
import sys

from ..filesystem import Directory
from .destination import UnsafeDestination
from .inventory import MANIFEST, MAX_TREE_BYTES, MAX_TREE_FILES, path_parts


def _identity(directory: Directory):
    observed = os.fstat(directory.descriptor)
    return observed.st_dev, observed.st_ino


class PosixStageWriter:
    """Create exclusive files and synchronize an already protected stage."""

    def __init__(self, directory: Directory):
        if sys.platform not in {"linux", "darwin"}:
            raise UnsafeDestination("No POSIX stage writer on this platform")
        permissions = os.fstat(directory.descriptor)
        if (not stat.S_ISDIR(permissions.st_mode) or permissions.st_uid != os.geteuid()
                or permissions.st_mode & 0o022 or directory.names()):
            raise UnsafeDestination("Stage must be private and initially empty")
        self.directory = directory
        self.directories = {(): _identity(directory)}
        self.files = set()
        self.bytes = 0
        self.finalized = False
        self.verified = False

    def _walk(self, parts, stack, *, create):
        current = self.directory
        for offset, segment in enumerate(parts):
            key = parts[:offset + 1]
            known = self.directories.get(key)
            if known is None:
                if not create:
                    raise UnsafeDestination("Unknown staged directory")
                os.mkdir(segment, 0o700, dir_fd=current.descriptor)
            current = stack.enter_context(current.directory(segment))
            actual = _identity(current)
            if actual[0] != self.directories[()][0] or (known is not None and actual != known):
                raise UnsafeDestination("Staged directory identity changed")
            self.directories[key] = actual
        return current

    def write(self, path: str, data: bytes):
        parts = path_parts(path)
        if self.finalized or parts[0] == MANIFEST:
            raise UnsafeDestination("Stage payload is sealed or reserved")
        self._write(parts, data)

    def _write(self, parts, data):
        if not isinstance(data, bytes):
            raise TypeError("Stage contents must be immutable bytes")
        is_manifest = parts == (MANIFEST,)
        if (parts in self.files or self.bytes + len(data) > MAX_TREE_BYTES
                or (not is_manifest and len(self.files) >= MAX_TREE_FILES)):
            raise ValueError("Stage entry conflicts or exceeds the approved budget")
        with ExitStack() as stack:
            parent = self._walk(parts[:-1], stack, create=True)
            descriptor = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o600, dir_fd=parent.descriptor)
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(data)
                stream.flush()
                if sys.platform == "darwin":
                    import fcntl

                    fcntl.fcntl(stream.fileno(), fcntl.F_FULLFSYNC)
                else:
                    os.fsync(stream.fileno())
        self.files.add(parts)
        self.bytes += len(data)

    def seal(self, manifest: bytes):
        """Install the manifest exclusively and synchronize directories bottom-up."""
        if self.finalized:
            raise UnsafeDestination("Stage already sealed")
        self.finalized = True
        self._write((MANIFEST,), manifest)
        for parts in sorted(self.directories, key=lambda value: (-len(value), value)):
            with ExitStack() as stack:
                directory = self._walk(parts, stack, create=False)
                os.fsync(directory.descriptor)
