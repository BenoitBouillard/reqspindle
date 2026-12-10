"""Exact POSIX identifiers for managed-output continuity checks."""

import ctypes
from dataclasses import dataclass
import errno
import os
import sys


class NativeIdentityError(ValueError):
    """The actual platform could not establish the necessary identity."""


@dataclass(frozen=True)
class PosixIdentity:
    platform: str
    device: int
    inode: int
    birth_ns: int | None

    def wire(self):
        return {
            "platform": self.platform, "device": str(self.device), "inode": str(self.inode),
            "birth_ns": str(self.birth_ns) if self.birth_ns is not None else None,
        }


class _Timestamp(ctypes.Structure):
    _fields_ = [
        ("seconds", ctypes.c_int64),
        ("nanoseconds", ctypes.c_uint32),
        ("reserved", ctypes.c_int32),
    ]


class _Statx(ctypes.Structure):
    # The Linux UAPI fixes the 256-byte layout. The trailing 112 bytes are
    # reserved here because later extensions do not affect inode continuity.
    _fields_ = [
        ("mask", ctypes.c_uint32), ("blksize", ctypes.c_uint32),
        ("attributes", ctypes.c_uint64), ("nlink", ctypes.c_uint32),
        ("uid", ctypes.c_uint32), ("gid", ctypes.c_uint32),
        ("mode", ctypes.c_uint16), ("padding", ctypes.c_uint16),
        ("inode", ctypes.c_uint64), ("size", ctypes.c_uint64),
        ("blocks", ctypes.c_uint64), ("attributes_mask", ctypes.c_uint64),
        ("atime", _Timestamp), ("birth", _Timestamp),
        ("ctime", _Timestamp), ("mtime", _Timestamp),
        ("rdev_major", ctypes.c_uint32), ("rdev_minor", ctypes.c_uint32),
        ("dev_major", ctypes.c_uint32), ("dev_minor", ctypes.c_uint32),
        ("remaining", ctypes.c_uint64 * 14),
    ]


def _linux_birth(descriptor, observed):
    statx = getattr(ctypes.CDLL(None, use_errno=True), "statx", None)
    if statx is None:
        return None
    statx.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_uint,
                      ctypes.POINTER(_Statx))
    statx.restype = ctypes.c_int
    if ctypes.sizeof(_Statx) != 256 or _Statx.birth.offset != 80:
        raise NativeIdentityError("Unexpected Linux statx layout")
    result = _Statx()
    basic_stats, btime, inode = 0x7ff, 0x800, 0x100
    empty_path, nofollow = 0x1000, 0x100
    if statx(descriptor, b"", empty_path | nofollow, basic_stats | btime, ctypes.byref(result)) != 0:
        code = ctypes.get_errno()
        if code in {errno.ENOSYS, errno.EOPNOTSUPP, errno.EINVAL}:
            return None
        raise OSError(code, os.strerror(code))
    if (not result.mask & inode or result.inode != observed.st_ino
            or os.makedev(result.dev_major, result.dev_minor) != observed.st_dev):
        raise NativeIdentityError("Linux statx and pinned handle disagree")
    return result.birth.seconds * 1_000_000_000 + result.birth.nanoseconds if result.mask & btime else None


def identity_for_handle(descriptor: int) -> PosixIdentity:
    """Bind the physical handle without resolving the original filesystem name."""
    observed = os.fstat(descriptor)
    if observed.st_ino <= 0 or observed.st_dev < 0:
        raise NativeIdentityError("Native device or inode identity is unavailable")
    if sys.platform == "linux":
        platform = "linux"
        birth = _linux_birth(descriptor, observed)
    elif sys.platform == "darwin":
        platform = "macos"
        birth = getattr(observed, "st_birthtime_ns", None)
    else:
        raise NativeIdentityError("No POSIX identity adapter on this platform")
    return PosixIdentity(platform, observed.st_dev, observed.st_ino,
                         birth if birth is not None and birth >= 0 else None)
