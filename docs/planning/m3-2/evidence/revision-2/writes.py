"""POSIX-only protocol seam probe with a subsequent invocation after interruption."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

OLD = b"v1\n"
NEW = b"v2\n"


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def observe(fd, name):
    try:
        child = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return None
    with os.fdopen(child, "rb") as stream:
        return os.fstat(stream.fileno()), stream.read()


def identity(observation):
    if observation is None:
        return None
    info, content = observation
    return info.st_dev, info.st_ino, content


def create(fd, name, data):
    child = os.open(name, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY, 0o600, dir_fd=fd)
    with os.fdopen(child, "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def replace(fd, name, data):
    create(fd, ".staged", data)
    os.replace(".staged", name, src_dir_fd=fd, dst_dir_fd=fd)


def manifest(data, version):
    return json.dumps({"exported_version": version, "sha256": fingerprint(data)},
                      separators=(",", ":"), sort_keys=True).encode()+b"\n"


def update(path, *, force=False, interfere=None, interrupt=False):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        observed_dir = os.fstat(fd)
        guide = observe(fd, "guide")
        state = observe(fd, "manifest")
        last = json.loads(state[1])
        if guide is not None and fingerprint(guide[1]) != last["sha256"] and not force:
            return "modified"
        if interfere:
            interfere()
        try:
            again = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError:
            return "changed"
        try:
            if not os.path.samestat(observed_dir, os.fstat(again)):
                return "changed"
        finally:
            os.close(again)
        if any(identity(observe(fd, name)) != identity(old)
               for name, old in (("guide", guide), ("manifest", state))):
            return "changed"
        if guide is None:
            create(fd, "guide", NEW)
        else:
            replace(fd, "guide", NEW)
        if interrupt:
            return "interrupted"
        if identity(observe(fd, "manifest")) != identity(state) or observe(fd, "guide")[1] != NEW:
            return "changed"
        replace(fd, "manifest", manifest(NEW, "2.0"))
        return "current"
    finally:
        os.close(fd)


def main(root):
    managed = root/"managed"
    managed.mkdir()
    guide = managed/"guide"
    tracking = managed/"manifest"
    guide.write_bytes(OLD)
    tracking.write_bytes(manifest(OLD, "1.0"))
    sibling = root/"hardlink"
    os.link(guide, sibling)
    assert update(managed, interrupt=True) == "interrupted"
    assert guide.read_bytes() == NEW and sibling.read_bytes() == OLD
    assert tracking.read_bytes() == manifest(OLD, "1.0")
    assert update(managed) == "modified"
    assert update(managed, force=True) == "current"
    assert tracking.read_bytes() == manifest(NEW, "2.0")

    assert update(managed, force=True, interfere=lambda: guide.write_bytes(b"external\n")) == "changed"
    assert guide.read_bytes() == b"external\n"
    assert update(managed, force=True, interfere=lambda: tracking.write_bytes(b"external\n")) == "changed"
    assert tracking.read_bytes() == b"external\n"
    tracking.write_bytes(manifest(NEW, "2.0"))
    outside = root/"outside"
    outside.mkdir()

    def move_ancestor():
        managed.rename(root/"moved")
        managed.symlink_to(outside, target_is_directory=True)

    assert update(managed, force=True, interfere=move_ancestor) == "changed"
    assert not list(outside.iterdir())
    fd = os.open(root/"moved", os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        create(fd, "exclusive", b"first")
        try:
            create(fd, "exclusive", b"second")
        except FileExistsError:
            pass
        else:
            raise AssertionError("existing file overwritten")
        assert observe(fd, "exclusive")[1] == b"first"
    finally:
        os.close(fd)
    print("POSIX exclusive collision, shared inode, interrupted invocation + retry/force,")
    print("concurrent guide/manifest edits and relocated ancestor with redirect verified")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-write-seams-") as directory:
        main(Path(directory))
