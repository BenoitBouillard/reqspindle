"""Volume and file identity readback from already opened Windows handles."""

import ctypes
from dataclasses import dataclass
import os
import re

from .native_identity import NativeIdentityError


@dataclass(frozen=True)
class WindowsIdentity:
    volume: str
    file_id: str
    created_filetime: int

    def wire(self):
        return {"platform": "windows", "volume": self.volume, "file_id": self.file_id,
                "created_filetime": str(self.created_filetime)}


if os.name == "nt":
    from ctypes import wintypes

    class _FileId(ctypes.Structure):
        _fields_ = [("serial", ctypes.c_uint64), ("identifier", ctypes.c_ubyte * 16)]

    class _BasicInfo(ctypes.Structure):
        _fields_ = [("creation", ctypes.c_int64), ("access", ctypes.c_int64),
                    ("write", ctypes.c_int64), ("change", ctypes.c_int64),
                    ("attributes", wintypes.DWORD)]

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _file_info = _kernel.GetFileInformationByHandleEx
    _file_info.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD)
    _file_info.restype = wintypes.BOOL
    _final_path = _kernel.GetFinalPathNameByHandleW
    _final_path.argtypes = (wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD)
    _final_path.restype = wintypes.DWORD
    _volume_info = _kernel.GetVolumeInformationByHandleW
    _volume_info.argtypes = (
        wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.LPDWORD,
        wintypes.LPDWORD, wintypes.LPDWORD, wintypes.LPWSTR, wintypes.DWORD,
    )
    _volume_info.restype = wintypes.BOOL


def identity_for_windows_handle(handle: int) -> WindowsIdentity:
    """Require a local NTFS volume GUID and an exact non-reparse file identity."""
    if os.name != "nt":
        raise NativeIdentityError("Windows native file identity unavailable")
    basic = _BasicInfo()
    file_id = _FileId()
    file_basic_info, file_id_info = 0, 18
    for kind, buffer in ((file_basic_info, basic), (file_id_info, file_id)):
        if not _file_info(handle, kind, ctypes.byref(buffer), ctypes.sizeof(buffer)):
            raise ctypes.WinError(ctypes.get_last_error())
    if basic.attributes & 0x400 or basic.creation <= 0 or not any(file_id.identifier):
        raise NativeIdentityError("No verifiable Windows identity for this entry")

    filesystem = ctypes.create_unicode_buffer(16)
    if not _volume_info(handle, None, 0, None, None, None, filesystem, len(filesystem)):
        raise ctypes.WinError(ctypes.get_last_error())
    if filesystem.value != "NTFS":
        raise NativeIdentityError("Managed Windows output requires a local NTFS volume")

    volume_name_guid = 1
    needed = _final_path(handle, None, 0, volume_name_guid)
    if needed == 0:
        raise ctypes.WinError(ctypes.get_last_error())
    if needed > 32768:
        raise NativeIdentityError("Windows physical name exceeds its native limit")
    name = ctypes.create_unicode_buffer(needed)
    size = _final_path(handle, name, len(name), volume_name_guid)
    if not size or size >= len(name):
        raise NativeIdentityError("Windows physical name could not be established")
    match = re.match(r"^\\\\\?\\Volume\{([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\}\\",
                     name.value, re.IGNORECASE)
    if match is None:
        raise NativeIdentityError("Windows physical name did not identify a volume GUID")
    return WindowsIdentity(f"Volume{{{match[1].lower()}}}", bytes(file_id.identifier).hex(), basic.creation)
