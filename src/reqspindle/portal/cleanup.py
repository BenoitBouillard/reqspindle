"""Restartable removal of an explicitly verified obsolete tree subset."""

import os
import stat
from hashlib import sha256

from ..filesystem import unsafe_stat
from .destination import UnsafeDestination, _check_name, _exact_lookup
from .inventory import MAX_TREE_BYTES, MAX_TREE_FILES, path_parts
from .native_identity import identity_for_handle


def _identity(info):
    return info.st_dev, info.st_ino


def _version(info):
    return _identity(info), info.st_size, info.st_ctime_ns, info.st_mtime_ns, info.st_nlink


def _verify_file(directory, name, size, digest):
    with directory.file(name) as (stream, opened):
        if opened.st_nlink != 1 or opened.st_size != size:
            raise UnsafeDestination("Obsolete file differs from its cleanup inventory")
        hashed = sha256()
        processed = 0
        while chunk := stream.read(min(1024 * 1024, size - processed + 1)):
            processed += len(chunk)
            if processed > size:
                raise UnsafeDestination("Obsolete file grew during verification")
            hashed.update(chunk)
        if (processed != size or hashed.hexdigest() != digest
                or _version(os.fstat(stream.fileno())) != _version(opened)
                or _version(directory.stat(name)) != _version(opened)):
            raise UnsafeDestination("Obsolete file differs from its cleanup inventory")
    return _version(opened)


def remove_verified_subset(parent, leaf, expected_identity, inventory, recheck, *, allow_missing=False):
    """Remove only matching files and empty inventoried directories, under the caller's lock.

    The caller must commit the exact cleanup inventory before the first removal.
    Missing expected members are admitted only for a replay of that same intent.
    """
    _check_name(leaf)
    if expected_identity["birth_ns"] is None:
        raise UnsafeDestination("Cleanup requires a native directory birth identity")

    files = {}
    prefixes = set()
    for entry in inventory:
        path = path_parts(entry["path"])
        if path in files or type(entry["size"]) is not int or entry["size"] < 0:
            raise UnsafeDestination("Cleanup inventory contains duplicate or invalid entries")
        files[path] = (entry["size"], entry["sha256"])
        prefixes.update(path[:idx] for idx in range(1, len(path)))
    if (files.keys() & prefixes or len(files) > MAX_TREE_FILES + 1
            or sum(size for size, _ in files.values()) > MAX_TREE_BYTES):
        raise UnsafeDestination("Cleanup inventory has path conflicts or exceeds the managed limits")

    recheck()
    if not _exact_lookup(parent, leaf):
        if allow_missing:
            return
        raise UnsafeDestination("Verified obsolete directory is missing")

    observed_files = {}
    observed_directories = {}
    with parent.directory(leaf) as root:
        if identity_for_handle(root.descriptor).wire() != expected_identity:
            raise UnsafeDestination("Obsolete directory identity changed")
        root_info = os.fstat(root.descriptor)

        def recheck_root():
            recheck()
            if not _exact_lookup(parent, leaf):
                raise UnsafeDestination("Obsolete directory disappeared before cleanup")
            current = parent.stat(leaf)
            if unsafe_stat(current) or not os.path.samestat(current, root_info):
                raise UnsafeDestination("Obsolete directory identity changed")

        def scan(directory, prefix):
            for name in sorted(directory.names()):
                path = (*prefix, name)
                info = directory.stat(name)
                if info.st_dev != root_info.st_dev or unsafe_stat(info):
                    raise UnsafeDestination("Obsolete directory contains a redirected entry")
                if path in files and stat.S_ISREG(info.st_mode):
                    observed_files[path] = _verify_file(directory, name, *files[path])
                elif path in prefixes and stat.S_ISDIR(info.st_mode):
                    with directory.directory(name) as child:
                        observed_directories[path] = _identity(os.fstat(child.descriptor))
                        scan(child, path)
                else:
                    raise UnsafeDestination("Obsolete directory contains an unlisted entry")

        scan(root, ())
        if not allow_missing and (observed_files.keys() != files.keys()
                                  or observed_directories.keys() != prefixes):
            raise UnsafeDestination("Initial cleanup requires the exact inventoried tree")

        def remove(directory, prefix):
            for name in sorted(directory.names()):
                path = (*prefix, name)
                recheck_root()
                if path in observed_files:
                    if _verify_file(directory, name, *files[path]) != observed_files[path]:
                        raise UnsafeDestination("Obsolete file changed before unlink")
                    if _version(directory.stat(name)) != observed_files[path]:
                        raise UnsafeDestination("Obsolete file name changed before unlink")
                    os.unlink(name, dir_fd=directory.descriptor)
                elif path in observed_directories:
                    with directory.directory(name) as child:
                        if _identity(os.fstat(child.descriptor)) != observed_directories[path]:
                            raise UnsafeDestination("Obsolete child directory changed")
                        remove(child, path)
                    current = directory.stat(name)
                    if unsafe_stat(current) or _identity(current) != observed_directories[path]:
                        raise UnsafeDestination("Obsolete child name changed before removal")
                    os.rmdir(name, dir_fd=directory.descriptor)
                else:
                    raise UnsafeDestination("Obsolete directory changed after preflight")
                os.fsync(directory.descriptor)

        remove(root, ())
        recheck_root()
    if unsafe_stat(named := parent.stat(leaf)) or not os.path.samestat(named, root_info):
        raise UnsafeDestination("Obsolete directory changed before removal")
    os.rmdir(leaf, dir_fd=parent.descriptor)
    os.fsync(parent.descriptor)
