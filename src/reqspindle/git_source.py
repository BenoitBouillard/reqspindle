"""Inspect a confined snapshot with local, noninteractive Git plumbing."""

from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile

from .filesystem import unsafe_stat
from .report import Problem

OID = re.compile(rb"(?:[a-f0-9]{40}|[a-f0-9]{64})")


@dataclass
class Source:
    commit: str
    workspace: str
    eligible: set[str]
    nested: set[str]


def trusted_git(root):
    search = []
    for entry in os.get_exec_path():
        path = Path(entry)
        if path.is_absolute() and not path.resolve().is_relative_to(root):
            search.append(str(path))
    executable = shutil.which("git", path=os.pathsep.join(search)) if search else None
    if not executable or Path(executable).resolve().is_relative_to(root):
        raise Problem("GIT_UNAVAILABLE")
    return executable


def git_command(executable, temporary):
    env = {
        key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR", "COMSPEC")
        if key in os.environ
    }
    env.update({
        "PATH": str(Path(executable).parent), "HOME": str(temporary),
        "XDG_CONFIG_HOME": str(temporary), "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ATTR_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1",
        "GIT_ALLOW_PROTOCOL": "", "LC_ALL": "C",
    })

    def run(*args, accepts=(0,)):
        result = subprocess.run(
            [executable, *args], cwd=temporary, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
        )
        if result.returncode not in accepts:
            raise Problem("GIT_INSPECTION_FAILED")
        return result

    return run


def copy_regular(directory, name, target):
    with directory.file(name) as (source, info):
        with target.open("wb") as stream:
            shutil.copyfileobj(source, stream, length=1024 * 1024)
        current = os.fstat(source.fileno())
        if (info.st_size, info.st_mtime_ns) != (current.st_size, current.st_mtime_ns):
            raise Problem("GIT_INSPECTION_FAILED")
        return info


def copy_metadata(directory, target, *, objects=False):
    for name in sorted(directory.names()):
        if objects and name == "info":
            with directory.directory(name) as info:
                if info.contains("alternates") or info.contains("http-alternates"):
                    raise Problem("GIT_INSPECTION_FAILED")
            continue
        if name.endswith((".lock", ".promisor")):
            raise Problem("GIT_INSPECTION_FAILED")
        info = directory.stat(name)
        if stat.S_ISDIR(info.st_mode):
            (target / name).mkdir()
            with directory.directory(name) as child:
                copy_metadata(child, target / name)
        else:
            copy_regular(directory, name, target / name)


def inspect_config(git, metadata, temporary):
    original = temporary / "original-config"
    copy_regular(metadata, "config", original)
    config = {}
    raw = git("config", "--file", str(original), "--no-includes", "--null", "--list").stdout
    for entry in raw.split(b"\0"):
        key, _, value = entry.partition(b"\n")
        if key:
            config[key.decode("ascii")] = value.decode("utf-8")
    if (config.get("core.bare", "false").lower() != "false" or "core.worktree" in config):
        raise Problem("GIT_ROOT_INVALID")
    if any(key.startswith("extensions.") and key != "extensions.objectformat" for key in config):
        raise Problem("GIT_INSPECTION_FAILED")
    object_format = config.get("extensions.objectformat", "sha1")
    if object_format not in {"sha1", "sha256"}:
        raise Problem("GIT_INSPECTION_FAILED")
    settings = {
        "core.repositoryformatversion": "1" if object_format == "sha256" else "0",
        "core.bare": "false", "core.symlinks": "false", "core.fsmonitor": "false",
        "core.filemode": "false" if os.name == "nt" else "true",
        "core.ignorecase": "false",
    }
    if object_format == "sha256":
        settings["extensions.objectformat"] = "sha256"
    # Preserve only settings that affect byte/metadata comparison. Each
    # value is passed to Git as an argument and written to fresh config.
    for key in ("core.autocrlf", "core.eol", "core.filemode"):
        if key in config:
            settings[key] = config[key]
    return settings, config.get("core.symlinks", "true").lower() != "false"


def populate_index_snapshot(root, mirror, tracked, symlinks):
    """Project names and Git-relevant bytes into a disposable worktree.

    Untracked files only need their names, except ignore/attribute files.
    The original checkout is never passed to Git.
    """
    nested = set()
    changed = False

    def visit(directory, target, prefix=()):
        nonlocal changed
        for name in sorted(directory.names()):
            if name.casefold() == ".git":
                continue
            logical = "/".join((*prefix, name))
            info = directory.stat(name)
            destination = target / name
            mode = tracked.get(logical)
            if unsafe_stat(info):
                if stat.S_ISLNK(info.st_mode) and mode == b"120000" and name not in {".gitignore", ".gitattributes"}:
                    link = (os.readlink(directory.path / name) if os.name == "nt"
                            else os.readlink(name, dir_fd=directory.descriptor))
                    destination.write_bytes(os.fsencode(link))
                else:
                    if mode:
                        changed = True
                    destination.touch()
            elif stat.S_ISDIR(info.st_mode):
                destination.mkdir()
                with directory.directory(name) as child:
                    if child.contains(".git"):
                        nested.add(logical)
                        if mode == b"160000":
                            raise Problem("GIT_INSPECTION_FAILED")
                        # A nested repository is untracked unless ignored as a directory.
                        (destination / ".reqspindle-nested-placeholder").touch()
                    else:
                        visit(child, destination, (*prefix, name))
            elif stat.S_ISREG(info.st_mode):
                if mode or name in {".gitignore", ".gitattributes"}:
                    try:
                        copied = copy_regular(directory, name, destination)
                    except OSError as exc:
                        raise Problem("INPUT_UNREADABLE", logical) from exc
                    destination.chmod(0o755 if copied.st_mode & stat.S_IXUSR else 0o644)
                    if mode == b"120000" and symlinks:
                        changed = True
                else:
                    destination.touch()
            elif mode:
                changed = True

    visit(root, mirror)
    return nested, changed


@contextmanager
def _isolated_git(root):
    if not root.contains(".git"):
        raise Problem("GIT_ROOT_INVALID")
    info = root.stat(".git")
    if unsafe_stat(info) or not stat.S_ISDIR(info.st_mode):
        raise Problem("GIT_ROOT_INVALID")
    executable = trusted_git(root.path)
    temp_root = Path(tempfile.gettempdir()).resolve()
    if temp_root.is_relative_to(root.path):
        raise Problem("GIT_INSPECTION_FAILED")
    try:
        with tempfile.TemporaryDirectory(prefix="reqspindle-") as scratch:
            temporary = Path(scratch)
            git = git_command(executable, temporary)
            meta_path = temporary / "metadata"
            meta_path.mkdir()
            mirror = temporary / "tree"
            mirror.mkdir()
            with root.directory(".git") as metadata:
                if any(metadata.contains(name) for name in ("commondir", "gitdir")):
                    raise Problem("GIT_ROOT_INVALID")
                settings, symlinks = inspect_config(git, metadata, temporary)
                for name in ("HEAD", "index", "packed-refs", "shallow"):
                    if metadata.contains(name):
                        copy_regular(metadata, name, meta_path / name)
                for name in ("refs", "objects"):
                    with metadata.directory(name) as child:
                        (meta_path / name).mkdir()
                        copy_metadata(child, meta_path / name, objects=name == "objects")
            for key, value in settings.items():
                git("config", "--file", str(meta_path / "config"), "--", key, value)
            args = ("--git-dir", str(meta_path), "--work-tree", str(mirror))
            head = git(*args, "rev-parse", "--verify", "HEAD^{commit}", accepts=(0, 1, 128))
            if head.returncode or not OID.fullmatch(head.stdout.strip()):
                raise Problem("GIT_HEAD_UNRESOLVED")
            yield git, args, mirror, head.stdout.strip().decode("ascii"), symlinks
    except Problem as exc:
        if str(exc) != "PATH_UNSAFE":
            raise
        raise Problem("GIT_INSPECTION_FAILED") from exc
    except (OSError, ValueError, UnicodeError) as exc:
        raise Problem("GIT_INSPECTION_FAILED") from exc


def inspect(root):
    with _isolated_git(root) as (git, args, mirror, commit, symlinks):
        flags = git(*args, "ls-files", "-v", "-z").stdout.split(b"\0")
        if any(entry and (entry[:1] == b"S" or entry[:1].islower()) for entry in flags):
            raise Problem("GIT_INSPECTION_FAILED")
        tracked = {}
        for entry in git(*args, "ls-files", "--stage", "-z").stdout.split(b"\0"):
            if entry:
                metadata, name = entry.split(b"\t", 1)
                tracked[os.fsdecode(name)] = metadata.split()[0]
        nested, changed = populate_index_snapshot(root, mirror, tracked, symlinks)
        untracked = git(*args, "ls-files", "-z", "--others", "--exclude-standard").stdout
        eligible = {*tracked, *(os.fsdecode(p) for p in untracked.split(b"\0") if p)}
        status = git(*args, "status", "--porcelain=v1", "-z", "--untracked-files=all").stdout
        return Source(commit,
                      "dirty" if status or changed else "clean", eligible, nested)


@contextmanager
def committed_media_classifier(root, expected_commit):
    """Compare emitted bytes to exact local blobs without checkout filters or fetching."""
    def unknown(*_):
        return "unknown"

    try:
        # Keep setup distinct from the caller's resource-collection failures.
        stack = ExitStack()
        git, args, _, commit, _ = stack.enter_context(_isolated_git(root))
    except (OSError, Problem):
        yield unknown
        return

    with stack:
        if commit != expected_commit:
            yield unknown
            return

        def classify(source, path, raw, digest):
            try:
                result = git(*args, "--literal-pathspecs", "ls-tree", "-z", "--full-tree", commit,
                             "--", path).stdout
                if not result:
                    return "supplemental"
                entry, terminal = result.split(b"\0")
                info, logical = entry.split(b"\t", 1)
                mode, kind, oid = info.split()
                if terminal or os.fsdecode(logical) != path or not OID.fullmatch(oid):
                    return "unknown"
                if kind != b"blob" or mode not in {b"100644", b"100755"}:
                    return "supplemental"
                revision = oid.decode("ascii")
                size = int(git(*args, "cat-file", "-s", revision).stdout)
                if size != len(raw):
                    return "supplemental"
                committed = git(*args, "cat-file", "blob", revision).stdout
                return "committed_match" if committed == raw else "supplemental"
            except (OSError, Problem, ValueError):
                return "unknown"

        yield classify


def prove_ignored_boundaries(root, boundaries):
    """Prove exact untracked ignored directory boundaries in the sanitized view."""
    with _isolated_git(root) as (git, args, mirror, commit, symlinks):
        tracked = {}
        for entry in git(*args, "ls-files", "--stage", "-z").stdout.split(b"\0"):
            if not entry:
                continue
            metadata, name = entry.split(b"\t", 1)
            tracked[os.fsdecode(name)] = metadata.split()[0]
        committed = {
            os.fsdecode(name) for name in git(*args, "ls-tree", "-r", "--name-only", "-z", commit).stdout.split(b"\0")
            if name
        }
        populate_index_snapshot(root, mirror, tracked, symlinks)
        protected = committed | tracked.keys()
        for boundary in boundaries:
            if any(name == boundary or name.startswith(boundary + "/") or boundary.startswith(name + "/")
                   for name in protected):
                return False
            # A directory ignored as a directory establishes descendant
            # exclusion. A child sample such as output/test.html does not.
            # check-ignore rejects pathspec magic, including Git's global
            # literal flag. The caller has already checked each component
            # against the portable, non-pattern destination grammar.
            checked = git(*args, "check-ignore", "--no-index", "--quiet", "--",
                          boundary + "/", accepts=(0, 1))
            if checked.returncode != 0:
                return False
    return True
