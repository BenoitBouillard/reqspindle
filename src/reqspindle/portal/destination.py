"""POSIX protected-parent primitives for managed output."""

from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import os
from pathlib import Path
import stat
import sys

from ..filesystem import Directory, open_directory, safe_segment, safe_windows_entry, unsafe_stat


class UnsafeDestination(ValueError):
    """The physical output boundary cannot be established."""


def rename_exclusive(source, name, destination, target):
    """Move a pinned directory entry without replacing any destination entry."""
    import ctypes
    import errno

    libc = ctypes.CDLL(None, use_errno=True)
    try:
        if sys.platform == "darwin":
            rename, flag = libc.renameatx_np, 0x00000004  # RENAME_EXCL
        else:
            rename, flag = libc.renameat2, 1  # RENAME_NOREPLACE
    except AttributeError as exc:
        raise OSError(errno.ENOTSUP, "Exclusive directory activation is unavailable") from exc
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    rename.restype = ctypes.c_int
    if rename(source.descriptor, os.fsencode(name), destination.descriptor, os.fsencode(target), flag):
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(destination.path / target))


def _check_name(name):
    if (not safe_segment(name) or not safe_windows_entry(name)
            or name.casefold() == ".git"):
        raise UnsafeDestination("Invalid destination component")


def _exact_lookup(directory, name):
    """Find an exact entry and reject even ambiguous case-folded aliases."""
    names = [entry for entry in directory.names() if entry.casefold() == name.casefold()]
    if names and names != [name]:
        raise UnsafeDestination("Ambiguous physical spelling")
    return bool(names)

def check_bound_name(parent, leaf, observed):
    """Recheck a previously observed entry immediately before mutating its name."""
    if not _exact_lookup(parent, leaf):
        raise UnsafeDestination("Verified entry disappeared")
    current = parent.stat(leaf)
    if (unsafe_stat(current) or not os.path.samestat(current, observed)
            or current.st_ctime_ns != observed.st_ctime_ns or current.st_mtime_ns != observed.st_mtime_ns):
        raise UnsafeDestination("Verified entry changed before its namespace transition")

def _stat(directory):
    return os.fstat(directory.descriptor)


def _check_directory(directory, device):
    observed = _stat(directory)
    if observed.st_dev != device:
        raise UnsafeDestination("Destination crosses a physical device boundary")
    if (observed.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
            and not observed.st_mode & stat.S_ISVTX):
        raise UnsafeDestination("Destination ancestry is writable by other principals")
    return observed


@dataclass(frozen=True)
class LockedParent:
    """An open physical chain and the as-yet untraversed suffix."""

    anchor: Directory
    ancestors: tuple[Directory, ...]
    remaining: tuple[str, ...]

    def recheck(self):
        for parent, child in zip(self.ancestors, self.ancestors[1:]):
            if not _exact_lookup(parent, child.path.name):
                raise UnsafeDestination("Destination ancestry no longer exists")
            current = parent.stat(child.path.name)
            if unsafe_stat(current) or not os.path.samestat(current, _stat(child)):
                raise UnsafeDestination("Destination ancestry changed")


def _check_protected_parent(info):
    if info.st_uid != os.geteuid() or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
        raise UnsafeDestination("Output requires an exclusively writable protected parent")


@contextmanager
def lock_existing_parent(path: Path, *, _exclusive_at: int | None = None):
    """Pin ancestry and hold overlap-aware nonblocking exclusion."""
    if sys.platform not in {"linux", "darwin"}:
        raise UnsafeDestination("No POSIX destination adapter for this operating system")
    import fcntl

    if not path.is_absolute() or path.anchor != "/" or len(path.parts) < 2:
        raise UnsafeDestination("Destination must identify a leaf below the volume root")
    components = path.parts[1:]
    for part in components:
        _check_name(part)

    with ExitStack() as stack:
        current = stack.enter_context(open_directory(Path("/")))
        ancestors = [current]
        device = _stat(current).st_dev
        anchor = None
        for index, name in enumerate(components):
            if index == len(components) - 1 or not _exact_lookup(current, name):
                remaining = components[index:]
                break
            before = _stat(current)
            if anchor is None:
                exclusive = index == _exclusive_at
                lock = fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH
                if exclusive:
                    _check_protected_parent(before)
                    anchor = current
                fcntl.flock(current.descriptor, lock | fcntl.LOCK_NB)
            child = stack.enter_context(current.directory(name))
            child_info = _check_directory(child, device)
            if before.st_mode & stat.S_ISVTX and child_info.st_uid not in (
                os.geteuid(), before.st_uid,
            ):
                raise UnsafeDestination("Destination uses foreign entries in sticky ancestry")
            ancestors.append(child)
            current = child
        observed = _check_directory(current, device)
        if anchor is None:
            if _exclusive_at is not None and _exclusive_at != len(ancestors) - 1:
                raise UnsafeDestination("Recorded journal anchor could not be reopened")
            _check_protected_parent(observed)
            fcntl.flock(current.descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            anchor = current
        parent = LockedParent(anchor, tuple(ancestors), remaining)
        parent.recheck()
        _exact_lookup(current, remaining[0])
        yield parent
