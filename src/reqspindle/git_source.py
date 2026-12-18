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

from .filesystem import stat_signature, temporary_root, unsafe_stat
from .report import Problem

OID = re.compile(rb"(?:[a-f0-9]{40}|[a-f0-9]{64})")


@dataclass
class Source:
    commit: str
    workspace: str
    eligible: set[str]
    nested: set[str]
    branch: str | None = None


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


def copy_regular(directory, name, target, *, expected=None):
    with directory.file(name) as (source, info):
        if expected is not None and stat_signature(info) != expected:
            raise Problem("INPUT_UNREADABLE")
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


def populate_index_snapshot(root, mirror, tracked, symlinks, *, deferred=None, observed=None):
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
            if observed is not None:
                observed[logical] = stat_signature(info)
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
                if deferred is not None and mode and name not in {".gitignore", ".gitattributes"}:
                    deferred[logical] = stat_signature(info)
                    destination.touch()
                    if mode == b"120000" and symlinks:
                        changed = True
                elif mode or name in {".gitignore", ".gitattributes"}:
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


def verify_unborn_head(git, args, metadata):
    branch = git(*args, "symbolic-ref", "--no-recurse", "-q", "HEAD", accepts=(0, 1, 128))
    ref = branch.stdout.rstrip(b"\n")
    if branch.returncode or not ref.startswith(b"refs/heads/"):
        raise Problem("GIT_HEAD_UNRESOLVED")
    name = ref.decode("utf-8")
    git("check-ref-format", name)

    # A dangling symbolic ref can be omitted from show-ref. Check the
    # confined loose entry as well as asking Git to enumerate packed and
    # loose branches. The status for an empty listing is portable.
    try:
        info = (metadata / name).lstat()
    except FileNotFoundError:
        pass
    else:
        if not stat.S_ISDIR(info.st_mode):
            raise Problem("GIT_HEAD_UNRESOLVED")
    heads = git(*args, "show-ref", "--heads", accepts=(0, 1))
    for line in heads.stdout.splitlines():
        oid, _, observed = line.partition(b" ")
        if (not OID.fullmatch(oid) or observed == ref
                or observed.startswith(ref + b"/") or ref.startswith(observed + b"/")):
            raise Problem("GIT_HEAD_UNRESOLVED")


@contextmanager
def _isolated_git(root, *, allow_unborn=False):
    if not root.contains(".git"):
        raise Problem("GIT_ROOT_INVALID")
    info = root.stat(".git")
    if unsafe_stat(info) or not stat.S_ISDIR(info.st_mode):
        raise Problem("GIT_ROOT_INVALID")
    executable = trusted_git(root.path)
    temp_root = temporary_root()
    if temp_root.is_relative_to(root.path):
        raise Problem("GIT_INSPECTION_FAILED")
    try:
        with tempfile.TemporaryDirectory(prefix="reqspindle-", dir=temp_root) as scratch:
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
                if not allow_unborn:
                    raise Problem("GIT_HEAD_UNRESOLVED")
                verify_unborn_head(git, args, meta_path)
            yield git, args, mirror, head.stdout.strip().decode("ascii"), symlinks
    except Problem as exc:
        if str(exc) != "PATH_UNSAFE":
            raise
        raise Problem("GIT_INSPECTION_FAILED") from exc
    except (OSError, ValueError, UnicodeError) as exc:
        raise Problem("GIT_INSPECTION_FAILED") from exc


def authorize_init(root):
    with _isolated_git(root, allow_unborn=True):
        pass


def tracked_paths(git, args):
    flags = git(*args, "ls-files", "-v", "-z").stdout.split(b"\0")
    if any(entry and (entry[:1] == b"S" or entry[:1].islower()) for entry in flags):
        raise Problem("GIT_INSPECTION_FAILED")
    tracked = {}
    for entry in git(*args, "ls-files", "--stage", "-z").stdout.split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            tracked[os.fsdecode(name)] = metadata.split()[0]
    return tracked


def eligible_paths(git, args, tracked):
    untracked = git(*args, "ls-files", "-z", "--others", "--exclude-standard").stdout
    return {*tracked, *(os.fsdecode(p) for p in untracked.split(b"\0") if p)}


def workspace_status(git, args, changed):
    status = git(*args, "status", "--porcelain=v1", "-z", "--untracked-files=all").stdout
    return "dirty" if status or changed else "clean"


def _branch(git, args):
    ref = git(*args, "symbolic-ref", "--no-recurse", "-q", "HEAD", accepts=(0, 1))
    if ref.returncode != 0:
        return None
    branch = ref.stdout.rstrip(b"\n").decode("utf-8")
    if not branch.startswith("refs/heads/"):
        raise Problem("GIT_INSPECTION_FAILED")
    return branch.removeprefix("refs/heads/")


def inspect(root, *, include_branch=False):
    with _isolated_git(root) as (git, args, mirror, commit, symlinks):
        tracked = tracked_paths(git, args)
        nested, changed = populate_index_snapshot(root, mirror, tracked, symlinks)
        eligible = eligible_paths(git, args, tracked)
        return Source(commit, workspace_status(git, args, changed), eligible, nested,
                      _branch(git, args) if include_branch else None)


class PreparedSource:
    """Eligibility and status operations on one disposable Git snapshot."""

    def __init__(self, root, git, args, mirror, commit, symlinks):
        self.root, self.git, self.args, self.mirror = root, git, args, mirror
        self.commit = commit
        self.pending = {}
        self.captured = {}
        self.observed = {}
        tracked = tracked_paths(git, args)
        self.nested, self.changed = populate_index_snapshot(
            root, mirror, tracked, symlinks, deferred=self.pending, observed=self.observed,
        )
        self.eligible = eligible_paths(git, args, tracked)
        self.branch = _branch(git, args)

    def capture(self, logical, raw, info):
        if logical not in self.pending:
            return
        signature = stat_signature(info)
        if self.pending[logical] != signature:
            raise Problem("INPUT_UNREADABLE", logical)
        destination = self.mirror / logical
        destination.write_bytes(raw)
        destination.chmod(0o755 if info.st_mode & stat.S_IXUSR else 0o644)
        self.captured[logical] = self.pending.pop(logical)

    def finish(self, selected):
        # A selected tracked entry is never read through the unbounded path.
        if self.pending.keys() & selected:
            raise Problem("INPUT_UNREADABLE")
        for logical, signature in (*self.captured.items(), *self.pending.items()):
            *parents, name = logical.split("/")
            with ExitStack() as stack:
                directory = self.root
                for part in parents:
                    directory = stack.enter_context(directory.directory(part))
                    if directory.contains(".git"):
                        raise Problem("INPUT_UNREADABLE", logical)
                if stat_signature(directory.stat(name)) != signature:
                    raise Problem("INPUT_UNREADABLE", logical)
                if logical in self.pending:
                    destination = self.mirror / logical
                    info = copy_regular(directory, name, destination, expected=signature)
                    destination.chmod(0o755 if info.st_mode & stat.S_IXUSR else 0o644)
        return workspace_status(self.git, self.args, self.changed)

def verify_observations(root, observed):
    """Recheck the worktree facts without reading selected artifact contents."""
    seen = set()

    def visit(directory, prefix=""):
        for name in directory.names():
            if name.casefold() == ".git":
                continue
            path = prefix + name
            info = directory.stat(name)
            if observed.get(path) != stat_signature(info):
                raise Problem("INPUT_UNREADABLE")
            seen.add(path)
            if stat.S_ISDIR(info.st_mode) and not unsafe_stat(info):
                with directory.directory(name) as child:
                    if not child.contains(".git"):
                        visit(child, path + "/")

    visit(root)
    if seen != observed.keys():
        raise Problem("INPUT_UNREADABLE")


def git_binding(root):
    """Observe metadata associations that can change the captured Git state."""
    observed = {}

    def visit(directory, prefix):
        for name in sorted(directory.names()):
            info = directory.stat(name)
            path = prefix + name
            observed[path] = stat_signature(info)
            if stat.S_ISDIR(info.st_mode) and not unsafe_stat(info):
                with directory.directory(name) as child:
                    visit(child, path + "/")

    with root.directory(".git") as metadata:
        observed[".git"] = metadata.identity()
        for name in ("config", "HEAD", "index", "packed-refs", "shallow", "refs"):
            if not metadata.contains(name):
                continue
            info = metadata.stat(name)
            observed[name] = stat_signature(info)
            if name == "refs":
                with metadata.directory(name) as refs:
                    visit(refs, "refs/")
    return observed


@contextmanager
def prepare(root):
    # Let the released inspection classify unsupported worktree types.
    before = git_binding(root) if root.contains(".git") and stat.S_ISDIR(root.stat(".git").st_mode) else None
    with _isolated_git(root) as (git, args, mirror, commit, symlinks):
        prepared = PreparedSource(root, git, args, mirror, commit, symlinks)
        if git_binding(root) != before:
            raise Problem("GIT_INSPECTION_FAILED")
        prepared.metadata_binding = before
        yield prepared
