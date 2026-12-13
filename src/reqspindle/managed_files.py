"""Confined filesystem operations for fixed onboarding output paths."""

from contextlib import ExitStack, closing, contextmanager
from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import stat
from uuid import uuid4

from . import filesystem as fs
from .report import Problem

READ_LIMIT = 5 * 1024 * 1024


def allowed_name(name):
    return (fs.safe_segment(name) and fs.safe_windows_entry(name)
            and name.casefold() != ".git")


def stat_optional(directory, name):
    try:
        return directory.stat(name)
    except FileNotFoundError:
        return None


def inspect_markers(directory, repository_seen, *, within_boundary, project_root=False):
    # Match marker spelling case-insensitively without following redirects.
    marker_names = {".git", "head", "objects", "refs", "packed-refs"}
    with closing(directory.entries()) as entries:
        names = {name.casefold(): name for name in entries if name.casefold() in marker_names}
    bare = {"head", "objects"} <= names.keys() and bool({"refs", "packed-refs"} & names.keys())
    if bare:
        raise Problem("DESTINATION_FORBIDDEN")
    marker = names.get(".git")
    if marker is None:
        return repository_seen, None
    info = directory.stat(marker)
    if repository_seen or (within_boundary and not project_root):
        raise Problem("DESTINATION_FORBIDDEN")
    if fs.unsafe_stat(info):
        raise Problem("DESTINATION_FORBIDDEN")
    if stat.S_ISDIR(info.st_mode):
        with directory.directory(marker) as metadata:
            ordinary = metadata.contains("HEAD") and metadata.contains("objects")
    else:
        ordinary = stat.S_ISREG(info.st_mode)
    return repository_seen or ordinary, (marker, fs.file_identity(info), info.st_mode)


@dataclass(frozen=True)
class FileState:
    identity: tuple
    digest: str


def read_state(directory, name):
    if stat_optional(directory, name) is None:
        return None, None
    with directory.file(name) as (stream, initial):
        if initial.st_size > READ_LIMIT:
            raise Problem("FILE_TOO_LARGE")
        raw = stream.read(READ_LIMIT + 1)
        final = os.fstat(stream.fileno())
        if (len(raw) > READ_LIMIT or len(raw) != initial.st_size
                or final.st_size != initial.st_size or final.st_mtime_ns != initial.st_mtime_ns):
            raise Problem("DESTINATION_CHANGED")
        return FileState(fs.file_identity(initial), sha256(raw).hexdigest()), raw


def mkdir(directory, name):
    if os.name == "nt":
        os.mkdir(directory.path / name)
    else:
        os.mkdir(name, dir_fd=directory.descriptor)


def exclusive_file(directory, name):
    if os.name == "nt":
        # CREATE_NEW + OPEN_REPARSE_POINT, holding every ancestor against rename.
        handle = fs._create(str(directory.path / name), 0x40000000, 0, None, 1,
                            0x00200000, None)
        if handle == fs._invalid:
            raise fs.ctypes.WinError(fs.ctypes.get_last_error())
        try:
            return fs.msvcrt.open_osfhandle(handle, os.O_WRONLY | os.O_BINARY)
        except BaseException:
            fs._close(handle)
            raise
    return os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                   mode=0o600, dir_fd=directory.descriptor)


def unlink(directory, name):
    if os.name == "nt":
        os.unlink(directory.path / name)
    else:
        os.unlink(name, dir_fd=directory.descriptor)


def publish(directory, staged, target, replace):
    if os.name == "nt":
        move = fs._kernel.MoveFileExW
        move.argtypes = (fs.wintypes.LPCWSTR, fs.wintypes.LPCWSTR, fs.wintypes.DWORD)
        move.restype = fs.wintypes.BOOL
        if not move(str(directory.path / staged), str(directory.path / target), int(replace)):
            raise fs.ctypes.WinError(fs.ctypes.get_last_error())
    elif replace:
        os.replace(staged, target, src_dir_fd=directory.descriptor, dst_dir_fd=directory.descriptor)
    else:
        os.link(staged, target, src_dir_fd=directory.descriptor,
                dst_dir_fd=directory.descriptor, follow_symlinks=False)


def write_bytes(descriptor, data, progress):
    remaining = memoryview(data)
    while remaining:
        count = os.write(descriptor, remaining)
        if count <= 0:
            raise OSError("Write made no progress")
        remaining = remaining[count:]
        if progress is not None:
            progress(len(data) - len(remaining))
    os.fsync(descriptor)


class WriteTree:
    def __init__(self, base, *, project=False):
        self.base = Path(base).absolute()
        if not self.base.is_absolute() or any(not allowed_name(part) for part in self.base.parts[1:]):
            raise Problem("DESTINATION_FORBIDDEN")
        self.project = project
        self.directories = {}
        self.created = []

    def directory(self, relative, *, preflight=False):
        return self.walk(self.base.joinpath(*relative), preflight=preflight)

    @contextmanager
    def walk(self, path, *, preflight=False):
        with ExitStack() as stack:
            current = stack.enter_context(fs.open_directory(Path(path.anchor)))
            repository_seen = False
            for index in range(len(path.parts)):
                prefix = Path(*path.parts[:index + 1])
                identity = current.identity() if current is not None else None
                if current is not None:
                    repository_seen, marker = inspect_markers(
                        current, repository_seen,
                        within_boundary=(prefix.is_relative_to(self.base)
                                         and prefix != self.base),
                        project_root=self.project and prefix == self.base,
                    )
                    if self.project and not prefix.is_relative_to(self.base) and repository_seen:
                        raise Problem("DESTINATION_FORBIDDEN")
                    observation = identity, marker
                else:
                    observation = None

                if preflight:
                    previous = self.directories.setdefault(prefix, observation)
                else:
                    previous = self.directories[prefix]
                if previous != observation:
                    raise Problem("DESTINATION_CHANGED")
                if index + 1 == len(path.parts):
                    break
                name = path.parts[index + 1]
                if current is not None and stat_optional(current, name) is not None:
                    current = stack.enter_context(current.directory(name))
                else:
                    current = None
            yield current

    def snapshot(self, relative):
        with self.directory(relative[:-1], preflight=True) as directory:
            return read_state(directory, relative[-1]) if directory is not None else (None, None)

    def preflight_new(self, paths):
        for relative in paths:
            with self.directory(relative[:-1], preflight=True) as directory:
                if directory is not None and stat_optional(directory, relative[-1]) is not None:
                    raise Problem("DESTINATION_EXISTS", "/".join(relative))

    def make_parents(self, relative):
        parent = self.base.joinpath(*relative)
        missing = [path for path in reversed((parent, *parent.parents))
                   if path in self.directories and self.directories[path] is None]
        for path in missing:
            # Paths above the selected destination are created only as its parents.
            prefix = path.parent
            with self.walk(prefix) as directory:
                mkdir(directory, path.name)
                self.created.append(str(path))
                with directory.directory(path.name) as child:
                    inspect_markers(child, False, within_boundary=True)
                    self.directories[path] = child.identity(), None

    def create(self, relative, data, progress):
        self.make_parents(relative[:-1])
        with self.directory(relative[:-1]) as directory:
            descriptor = exclusive_file(directory, relative[-1])
            try:
                progress(0)
                write_bytes(descriptor, data, progress)
            finally:
                os.close(descriptor)

    def managed_publish(self, relative, data, expected, dependent, dependent_state):
        """Check both members of the guide/manifest pair immediately before publication."""
        name = relative[-1]
        stage = ".reqspindle-" + uuid4().hex + ".tmp"
        with self.directory(relative[:-1]) as initial_directory:
            descriptor = exclusive_file(initial_directory, stage)
            staged_identity = None
            try:
                try:
                    staged_identity = fs.file_identity(os.fstat(descriptor))
                    write_bytes(descriptor, data, None)
                finally:
                    os.close(descriptor)
                with self.directory(relative[:-1]) as directory:
                    if (read_state(directory, name)[0] != expected
                            or read_state(directory, dependent)[0] != dependent_state
                            or read_state(directory, stage)[0] != FileState(
                                staged_identity, sha256(data).hexdigest())):
                        raise Problem("DESTINATION_CHANGED", "/".join(relative))
                    publish(directory, stage, name, replace=expected is not None)
                    installed, _ = read_state(directory, name)
                    if installed != FileState(staged_identity, sha256(data).hexdigest()):
                        raise Problem("DESTINATION_CHANGED", "/".join(relative))
                    return installed
            finally:
                info = stat_optional(initial_directory, stage)
                if staged_identity is not None and info is not None and fs.file_identity(info) == staged_identity:
                    unlink(initial_directory, stage)
