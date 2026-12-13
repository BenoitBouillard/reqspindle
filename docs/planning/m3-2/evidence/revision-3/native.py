"""Focused native write probe. Run under the installed v0.3.1 wheel."""
from contextlib import contextmanager
import os
from pathlib import Path
import tempfile

from reqspindle.filesystem import open_directory
from reqspindle.report import Problem


def posix(root):
    fd = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
    unrelated = root/"unrelated"
    unrelated.write_bytes(b"untouched")
    try:
        for index, occupied in enumerate((False, True)):
            stage, guide = f".stage-{index}", f"guide-{index}"
            out = os.open(stage, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY,
                          0o600, dir_fd=fd)
            with os.fdopen(out, "wb") as stream:
                stream.write(b"complete and flushed bytes")
                stream.flush()
                os.fsync(stream.fileno())
                assert not (root/guide).exists()
            if occupied:
                (root/guide).write_bytes(b"created by competitor")
            try:
                os.link(stage, guide, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
            except FileExistsError:
                assert occupied
            else:
                assert not occupied
                assert (root/stage).stat().st_ino == (root/guide).stat().st_ino
            finally:
                os.unlink(stage, dir_fd=fd)
            assert not (root/stage).exists()
            assert (root/guide).read_bytes() == (
                b"created by competitor" if occupied else b"complete and flushed bytes"
            )
            assert unrelated.read_bytes() == b"untouched"
        with open_directory(root) as directory:
            with directory.file("guide-0") as (opened, info):
                assert opened.read() == b"complete and flushed bytes" and info.st_nlink == 1
        print("staged link published complete bytes, competitor preserved, stage removed in both cases")
    finally:
        os.close(fd)


def windows(root):
    import ctypes
    from ctypes import wintypes
    import msvcrt

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
    create.restype = wintypes.HANDLE
    close = kernel.CloseHandle
    close.argtypes = (wintypes.HANDLE,)
    move = kernel.MoveFileExW
    move.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD)
    move.restype = wintypes.BOOL
    handle_error = ctypes.c_void_p(-1).value

    def stage(path, content):
        handle = create(str(path), 0x40000000, 0, None, 1, 0x00200000, None)
        if handle == handle_error:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            fd = msvcrt.open_osfhandle(handle, os.O_WRONLY | os.O_BINARY)
        except OSError:
            close(handle)
            raise
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())

    def publish(source, target, replace=False):
        if not move(str(source), str(target), 1 if replace else 0):
            raise ctypes.WinError(ctypes.get_last_error())

    @contextmanager
    def pinned_path(path):
        chain = (*reversed(path.parents), path)
        from contextlib import ExitStack
        with ExitStack() as stack:
            for part in chain:
                directory = stack.enter_context(open_directory(part))
            yield directory

    managed = root/"managed"
    managed.mkdir()
    with pinned_path(managed) as anchored:
        guide = managed/"guide"
        stage(guide, b"old")
        try:
            stage(guide, b"clobber")
        except OSError as error:
            assert error.winerror in (80, 183)
        else:
            raise AssertionError("CREATE_NEW replaced content")
        sibling = root/"shared"
        os.link(guide, sibling)
        staged = managed/".staged"
        stage(staged, b"new")
        with anchored.file("guide") as (stream, initial):
            assert stream.read() == b"old" and initial.st_nlink == 2
            try:
                publish(staged, guide, replace=True)
            except OSError as error:
                assert error.winerror in (5, 32)
            else:
                raise AssertionError("replacement ignored target share-delete denial")
        publish(staged, guide, replace=True)
        assert guide.read_bytes() == b"new" and sibling.read_bytes() == b"old"
        stage(staged, b"publish-only-if-absent")
        try:
            publish(staged, guide)
        except OSError as error:
            assert error.winerror in (80, 183)
        else:
            raise AssertionError("absence publication clobbered")
        publish(staged, managed/"missing")
        try:
            managed.rename(root/"moved")
        except OSError as error:
            assert error.winerror in (5, 32)
        else:
            raise AssertionError("ancestor rename succeeded with pinned directory")
    redirect = root/"redirect"
    try:
        redirect.symlink_to(managed, target_is_directory=True)
    except OSError as error:
        raise SystemExit(f"INCOMPLETE: create a native reparse fixture and retry: {error}") from error
    try:
        with pinned_path(redirect):
            raise AssertionError("redirect admitted")
    except Problem as error:
        assert str(error) == "PATH_UNSAFE"
    print("CREATE_NEW, no-clobber move, share-delete, hard link, pinned ancestor and reparse verified")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-native-") as directory:
        root = Path(directory).resolve()
        print("platform", os.name, os.uname().sysname if hasattr(os,"uname") else os.environ.get("OS"))
        windows(root) if os.name == "nt" else posix(root)
