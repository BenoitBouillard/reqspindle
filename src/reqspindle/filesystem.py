"""Confined file reads and case-sensitive, segment-based discovery."""

from contextlib import closing, contextmanager
from contextvars import ContextVar
from fnmatch import fnmatchcase
import os
from pathlib import Path
import re
import stat
import tempfile

from .report import Problem

FILE_LIMIT = 5 * 1024 * 1024
TOTAL_LIMIT = 100 * 1024 * 1024
FILE_COUNT = 10_000
DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])", re.IGNORECASE)
_temporary_root = ContextVar("reqspindle_temporary_root", default=None)


def temporary_root():
    return _temporary_root.get() or Path(tempfile.gettempdir()).resolve()


@contextmanager
def use_temporary_root(path):
    """Keep nested Git and portal staging within the selected temporary policy."""
    token = _temporary_root.set(path)
    try:
        yield
    finally:
        _temporary_root.reset(token)


def safe_windows_entry(name):
    """Reject names that Win32 could interpret as devices or alternate streams."""
    return (
        name not in ("", ".", "..") and not name.endswith((" ", "."))
        and not any(ch in '\\/:<>|"*?' or ord(ch) < 32 or ord(ch) == 127 for ch in name)
        and not DEVICE.fullmatch(name.split(".", 1)[0].rstrip(" "))
        and name.split(".", 1)[0].rstrip(" ").upper() not in {"CONIN$", "CONOUT$"}
    )


def unsafe_stat(info):
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


if os.name == "nt":
    import ctypes
    from ctypes import wintypes
    import msvcrt

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _create = _kernel.CreateFileW
    _create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
    _create.restype = wintypes.HANDLE
    _close = _kernel.CloseHandle
    _close.argtypes = (wintypes.HANDLE,)
    _invalid = ctypes.c_void_p(-1).value

    def windows_handle(path, directory):
        # Open the final entry itself. Denying share-delete pins the name
        # while callers inspect it and open descendants.
        flags = 0x00200000 | (0x02000000 if directory else 0)
        # Attribute-only access does not enforce Windows file sharing. Request
        # FILE_LIST_DIRECTORY so denying FILE_SHARE_DELETE actually pins the directory.
        access = 0x81 if directory else 0x80000000
        handle = _create(str(path), access, 3, None, 3, flags, None)
        if handle == _invalid:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            info = path.lstat()
            if unsafe_stat(info) or not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)):
                raise Problem("PATH_UNSAFE")
            return handle
        except BaseException:
            _close(handle)
            raise


class Directory:
    def __init__(self, path, descriptor):
        self.path = path
        self.descriptor = descriptor

    def names(self):
        return os.listdir(self.path if os.name == "nt" else self.descriptor)

    def entries(self):
        target = self.path if os.name == "nt" else self.descriptor
        with os.scandir(target) as entries:
            for entry in entries:
                yield entry.name

    def identity(self):
        info = self.path.lstat() if os.name == "nt" else os.fstat(self.descriptor)
        return file_identity(info)

    def stat(self, name):
        if os.name == "nt":
            if not safe_windows_entry(name):
                raise Problem("PATH_UNSAFE")
            return (self.path / name).lstat()
        return os.stat(name, dir_fd=self.descriptor, follow_symlinks=False)

    def contains(self, name):
        try:
            self.stat(name)
        except FileNotFoundError:
            return False
        return True

    @contextmanager
    def directory(self, name):
        info = self.stat(name)
        if not stat.S_ISDIR(info.st_mode) or unsafe_stat(info):
            raise Problem("PATH_UNSAFE")
        with open_directory(self.path / name, self.descriptor) as child:
            opened = (self.path / name).lstat() if os.name == "nt" else os.fstat(child.descriptor)
            if not os.path.samestat(info, opened):
                raise Problem("PATH_UNSAFE")
            yield child

    @contextmanager
    def file(self, name):
        initial = self.stat(name)
        if unsafe_stat(initial) or not stat.S_ISREG(initial.st_mode):
            raise Problem("PATH_UNSAFE")
        if os.name == "nt":
            handle = windows_handle(self.path / name, directory=False)
            try:
                descriptor = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
            except BaseException:
                _close(handle)
                raise
        else:
            descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                 dir_fd=self.descriptor)
        with os.fdopen(descriptor, "rb") as stream:
            actual = os.fstat(stream.fileno())
            if not stat.S_ISREG(actual.st_mode) or not os.path.samestat(initial, actual):
                raise Problem("PATH_UNSAFE")
            yield stream, actual


@contextmanager
def open_directory(path, parent=None):
    if os.name == "nt":
        descriptor = windows_handle(path, directory=True)
        close = _close
    else:
        if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
            raise Problem("PATH_UNSAFE")
        descriptor = os.open(path if parent is None else path.name,
                             os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY, dir_fd=parent)
        close = os.close
    try:
        yield Directory(path, descriptor)
    finally:
        close(descriptor)


def safe_segment(name, pattern=False):
    illegal = '\\:[]?<>|"'
    return (
        name not in ("", ".", "..") and not name.endswith((" ", "."))
        and not any(ch in illegal or ord(ch) < 32 or ord(ch) == 127 for ch in name)
        and not DEVICE.fullmatch(name.split(".", 1)[0].rstrip(" "))
        and ("**" not in name if pattern else "*" not in name)
        and not any(0xD800 <= ord(ch) <= 0xDFFF for ch in name)
    )


def patterns(includes):
    result = []
    for pattern in includes:
        parts = pattern.split("/")
        if not all(safe_segment(part, pattern=True) for part in parts):
            raise Problem("CONFIG_INVALID")
        result.append(parts)
    return result


def file_identity(info):
    if not info.st_ino:
        raise Problem("PATH_UNSAFE")
    return info.st_dev, info.st_ino


def stat_signature(info):
    return file_identity(info), info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def anchor_directory(path, stack):
    """Pin each component without resolving symbolic links or reparse points."""
    path = Path(path).absolute()
    if any(not safe_segment(part) or not safe_windows_entry(part) for part in path.parts[1:]):
        raise Problem("PATH_UNSAFE")
    directory = stack.enter_context(open_directory(Path(path.anchor)))
    for part in path.parts[1:]:
        directory = stack.enter_context(directory.directory(part))
    return directory


def walk_directory(path, stack):
    """Anchor a literal path, checking entries even when followed by '..'."""
    path = Path(path)
    if not path.is_absolute():
        raise Problem("PATH_UNSAFE")
    chain = [stack.enter_context(open_directory(Path(path.anchor)))]
    traversed = [(chain[0].path, chain[0].identity())]
    for part in path.parts[1:]:
        if part == "..":
            if len(chain) > 1:
                chain.pop()
            continue
        if not safe_segment(part) or not safe_windows_entry(part):
            raise Problem("PATH_UNSAFE")
        chain.append(stack.enter_context(chain[-1].directory(part)))
        traversed.append((chain[-1].path, chain[-1].identity()))
    return chain[-1], tuple(item.identity() for item in chain), tuple(traversed)


def discover(root, includes, eligible, forbidden, on_error, *,
             check_git=True, entry_limit=None, observe=None, file_count=None):
    """Visit matching paths using either Git eligibility or configured filenames."""
    entries_seen = 0
    if file_count is None:
        file_count = FILE_COUNT

    def names(directory):
        nonlocal entries_seen
        if entry_limit is None:
            yield from directory.names()
            return
        with closing(directory.entries()) as entries:
            for name in entries:
                if name.casefold() == ".git":
                    continue
                entries_seen += 1
                if entries_seen > entry_limit:
                    raise Problem("INPUT_ENTRY_LIMIT")
                yield name
    selected = set()

    def visit(directory, prefix, pending):
        for name in sorted(names(directory)):
            if name.casefold() == ".git":
                continue
            matching = [parts[1:] for parts in pending if fnmatchcase(name, parts[0])]
            if not matching:
                continue
            logical = "/".join((*prefix, name))
            final = [] in matching and name.endswith((".yaml", ".md"))
            continuations = [parts for parts in matching if parts]
            if not final and not continuations:
                continue
            try:
                info = directory.stat(name)
                if (not safe_segment(name) or unsafe_stat(info) or logical in forbidden):
                    raise Problem("PATH_UNSAFE")
                if stat.S_ISDIR(info.st_mode) and continuations:
                    with directory.directory(name) as subdir:
                        if check_git and subdir.contains(".git"):
                            raise Problem("PATH_UNSAFE")
                        if observe is not None:
                            observe(logical, subdir.identity())
                        visit(subdir, (*prefix, name), continuations)
                elif final:
                    if not stat.S_ISREG(info.st_mode):
                        raise Problem("PATH_UNSAFE")
                    if eligible is None or logical in eligible:
                        selected.add(logical)
                        if observe is not None:
                            observe(logical, file_identity(info))
                        if len(selected) > file_count:
                            raise Problem("INPUT_COUNT_LIMIT")
            except Problem as exc:
                if str(exc) != "PATH_UNSAFE":
                    raise
                on_error("PATH_UNSAFE", logical if safe_segment(name) else None)
            except OSError as exc:
                raise Problem("INPUT_UNREADABLE") from exc

    visit(root, (), includes)
    return sorted(selected)


def read_input(root, logical, remaining, *, file_limit=FILE_LIMIT, check_git=True,
               observe=None, verify=None, capture=None):
    parts = logical.split("/")

    def read(directory, index):
        name = parts[index]
        if index < len(parts) - 1:
            with directory.directory(name) as child:
                if check_git and child.contains(".git"):
                    raise Problem("PATH_UNSAFE")
                if verify is not None:
                    verify("/".join(parts[:index + 1]), child.identity())
                if observe is not None:
                    observe("/".join(parts[:index + 1]), child.identity())
                return read(child, index + 1)
        with directory.file(name) as (stream, info):
            if verify is not None:
                verify(logical, file_identity(info))
            if info.st_size > file_limit:
                raise Problem("INPUT_FILE_LIMIT")
            if info.st_size > remaining:
                raise Problem("INPUT_TOTAL_LIMIT")
            raw = stream.read(min(file_limit, remaining) + 1)
            final = os.fstat(stream.fileno())
            if (final.st_size, final.st_mtime_ns) != (info.st_size, info.st_mtime_ns):
                raise Problem("INPUT_UNREADABLE")
            if len(raw) > file_limit:
                raise Problem("INPUT_FILE_LIMIT")
            if len(raw) > remaining:
                raise Problem("INPUT_TOTAL_LIMIT")
            if observe is not None:
                observe(logical, file_identity(info))
            if capture is not None:
                # Associate consumed bytes with the entry opened for the read.
                # The caller compares this observation with its later snapshot.
                capture(raw, info)
            return raw

    return read(root, 0)
