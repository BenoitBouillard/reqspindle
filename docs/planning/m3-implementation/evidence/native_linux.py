"""Planning-only probes on disposable Linux directories, not an M3 adapter."""
import ctypes as C
import errno
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

libc = C.CDLL(None, use_errno=True)
libc.renameat2.argtypes = [C.c_int, C.c_char_p, C.c_int, C.c_char_p, C.c_uint]
libc.statx.argtypes = [C.c_int, C.c_char_p, C.c_int, C.c_uint, C.c_void_p]

def rename(fd, old, new):
    result = libc.renameat2(fd, old.encode(), fd, new.encode(), 1)
    return 0 if result == 0 else C.get_errno()

def birth(fd, name):
    buf = C.create_string_buffer(256)
    rc = libc.statx(fd, name.encode(), 0x100, 0x800, buf)
    assert rc == 0, C.get_errno()
    assert int.from_bytes(buf.raw[:4], sys.byteorder) & 0x800
    return os.stat(name,dir_fd=fd,follow_symlinks=False).st_ino, buf.raw[80:92].hex()  # statx btime: seconds then nanoseconds (Linux UAPI).

with tempfile.TemporaryDirectory(prefix="m3-native-") as raw:
    root = Path(raw)
    for name in ("active", "stage", "existing"):
        (root/name).mkdir()
    (root/"alias").symlink_to(root/"stage")
    fd = os.open(root, os.O_DIRECTORY)
    try:
        try:
            os.open("alias", os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
        except OSError as err:
            assert err.errno in (errno.ENOTDIR, errno.ELOOP)
        else:
            raise AssertionError("directory alias followed")
        print("relative directory open rejects symlink")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        script = """
import fcntl, os, sys
fd = os.open(sys.argv[1], os.O_DIRECTORY)
try:
    fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
except BlockingIOError:
    sys.exit(71)
"""
        child = subprocess.run([sys.executable, "-c", script, raw], check=False)
        assert child.returncode == 71
        print("exclusive ancestor lock blocks shared lock in another process")
        assert rename(fd, "stage", "existing") == errno.EEXIST
        assert (root/"stage").is_dir() and (root/"existing").is_dir()
        print("no-replace rename preserves occupied target")
        old = birth(fd, "active")
        assert rename(fd, "active", "backup") == 0
        assert rename(fd, "stage", "active") == 0
        os.fsync(fd)
        assert birth(fd, "backup") == old
        assert birth(fd, "active") != old
        print("completed namespace sync and statx birth identity follows old inode")
        assert rename(fd, "active", "quarantine") == 0
        assert rename(fd, "backup", "active") == 0
        os.fsync(fd)
        assert birth(fd, "active") == old
        print("inverse no-replace sequence restores prior inode")
    finally:
        os.close(fd)
print(json.dumps({"scope": "disposable Linux filesystem only", "kernel": os.uname().release,
                  "filesystem":subprocess.check_output(["stat","-f","-c","%T","/tmp"],text=True).strip()}))
