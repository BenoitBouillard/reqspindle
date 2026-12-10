"""POSIX protected-parent primitives for future managed output transactions."""

from contextlib import ExitStack, contextmanager
import ctypes
from dataclasses import dataclass
import errno
import os
from hashlib import sha256
from pathlib import Path
import stat
import sys

from ..filesystem import Directory, open_directory, safe_segment, safe_windows_entry, unsafe_stat


class UnsafeDestination(ValueError):
    """The physical output boundary cannot be established."""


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



def journal_leaf(suffix):
    """Stable anchor name based on the exact remaining destination path."""
    if not suffix:
        raise UnsafeDestination("Journal suffix is empty")
    for component in suffix:
        _check_name(component)
    return ".reqspindle-journal-" + sha256("/".join(suffix).encode("utf-8")).hexdigest()


def _discover_journal(plan, components):
    matches = []
    for index, directory in enumerate(plan.ancestors):
        name = journal_leaf(components[index:])
        if not _exact_lookup(directory, name):
            continue
        info = directory.stat(name)
        if (unsafe_stat(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or info.st_uid != os.geteuid() or info.st_mode & 0o077):
            raise UnsafeDestination("Journal entry does not have protected ownership")
        matches.append((index, name, info.st_dev, info.st_ino))
    if len(matches) > 1:
        raise UnsafeDestination("Multiple candidate journals bind the destination")
    return matches[0] if matches else None


@contextmanager
def lock_journal_anchor(path: Path):
    """Rediscover a fixed ancestor anchor and reacquire it exclusively."""
    components = path.parts[1:]
    with lock_existing_parent(path) as initial:
        match = _discover_journal(initial, components)
        if match is None or match[0] == len(initial.ancestors) - 1:
            yield initial, match[1] if match else None
            return
    with lock_existing_parent(path, _exclusive_at=match[0]) as recovered:
        if _discover_journal(recovered, components) != match:
            raise UnsafeDestination("Journal changed while acquiring exclusive anchor")
        recovered.recheck()
        yield recovered, match[1]

def rename_exclusive(parent: Directory, source: str, destination: str):
    """Perform a same-parent native rename that cannot clobber an existing entry."""
    _check_name(source)
    _check_name(destination)
    if not _exact_lookup(parent, source):
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), source)
    source_info = parent.stat(source)
    if unsafe_stat(source_info) or not (
        stat.S_ISDIR(source_info.st_mode)
        or (stat.S_ISREG(source_info.st_mode) and source_info.st_nlink == 1)
    ):
        raise UnsafeDestination("Source is not a movable managed entry")
    if _exact_lookup(parent, destination):
        raise FileExistsError(errno.EEXIST, os.strerror(errno.EEXIST), destination)
    library = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "linux":
        rename = getattr(library, "renameat2", None)
        flags = 1  # RENAME_NOREPLACE
    elif sys.platform == "darwin":
        rename = getattr(library, "renameatx_np", None)
        flags = 4  # RENAME_EXCL
    else:
        rename = None
    if rename is None:
        raise UnsafeDestination("No native exclusive rename is available")
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    rename.restype = ctypes.c_int
    if rename(parent.descriptor, os.fsencode(source), parent.descriptor, os.fsencode(destination),
              flags) != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), destination)


def prove_project_exclusion(root, boundaries, engineering, resource_patterns):
    """Require all in-project transaction boundaries outside discovery and Git."""
    from fnmatch import fnmatchcase

    from ..git_source import prove_ignored_boundaries

    if engineering is None or not boundaries:
        raise UnsafeDestination("No authorized engineering context for in-project output")
    for path in boundaries:
        parts = path.split("/")
        for part in parts:
            _check_name(part)
        if parts[0] == "reqspindle.yaml" or any(
            all(fnmatchcase(part, segment) for part, segment in zip(parts, pattern))
            for pattern in (*engineering.includes, *resource_patterns)
        ):
            raise UnsafeDestination("Output may overlap authored source inputs")
    if not prove_ignored_boundaries(root, boundaries):
        raise UnsafeDestination("Output lacks an untracked ignored directory boundary")
