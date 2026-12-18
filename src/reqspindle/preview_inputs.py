"""Observe live-preview inputs through the same confined source rules as build."""

from contextlib import ExitStack
import os
from pathlib import Path
import stat

from . import filesystem as fs
from .configuration import CONFIG_PATH, read_common, resolve_engineering
from .documents import parse_reference
from .evaluation import Evaluation
from .federation import Budget, SourceInput, admit, load_member
from .git_source import inspect
from .graph import envelope, structural_error
from .parsing import parse
from .portal.options import PortalOverrides, resolve_member_portal_options, resolve_portal_options
from .report import Problem


def _stamp(root, logical):
    """Observe metadata for one confined candidate, including unavailable files."""
    with ExitStack() as stack:
        directory = root
        try:
            parts = logical.split("/")
            for name in parts[:-1]:
                directory = stack.enter_context(directory.directory(name))
                if directory.contains(".git"):
                    return "nested"
            info = directory.stat(parts[-1])
            if fs.unsafe_stat(info) or not stat.S_ISREG(info.st_mode):
                return "unsafe"
            return fs.stat_signature(info)
        except (OSError, Problem) as exc:
            return type(exc).__name__


def preview_temporary_root(root, common):
    """Select an external temporary parent without probing it by writing."""
    roots = {root.path}
    identities = {root.identity()}
    if common.context == "federated-project":
        for declared in common.document["sources"].values():
            path = root.path / declared
            roots.add(Path(os.path.abspath(path)))
            with ExitStack() as stack:
                try:
                    member, _, _ = fs.walk_directory(path, stack)
                    identities.add(member.identity())
                except FileNotFoundError:
                    pass  # The lexical boundary still applies if the source appears.
                except (OSError, Problem) as exc:
                    raise Problem("PREVIEW_STORAGE_UNAVAILABLE") from exc

    boundaries = tuple(Path(str(path).casefold()) for path in roots)
    preferred = [os.environ[key] for key in ("TMPDIR", "TEMP", "TMP") if os.environ.get(key)]
    for candidate in (*preferred, "/tmp", "/var/tmp"):
        try:
            base = Path(candidate).resolve(strict=True)
            if (any(Path(str(base).casefold()).is_relative_to(path) for path in boundaries)
                    or any(part.casefold() == ".git" for part in base.parts)):
                continue
            info = base.stat()
            if (not stat.S_ISDIR(info.st_mode) or not os.access(base, os.W_OK | os.X_OK)
                    or info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
                continue
            if all(fs.file_identity(path.stat()) not in identities for path in (base, *base.parents)):
                return base
        except (OSError, Problem, RuntimeError):
            continue
    raise Problem("PREVIEW_STORAGE_UNAVAILABLE")


class PreviewInputs:
    def __init__(self, path):
        self.path = path
        self.declarations = {}

    def sample(self, prepare_storage):
        previous, self.declarations = self.declarations, {}
        with ExitStack() as stack:
            try:
                root = fs.anchor_directory(self.path, stack)
            except (OSError, Problem) as exc:
                return type(exc).__name__
            stamp = (root.identity(), _stamp(root, CONFIG_PATH))
            try:
                common = read_common(root)
                options = resolve_portal_options(common, PortalOverrides())
                temporary = preview_temporary_root(root, common)
                if fs.stat_signature(root.stat(CONFIG_PATH)) != common.file_binding:
                    raise Problem("INPUT_UNREADABLE")
                prepare_storage(temporary)
                with fs.use_temporary_root(temporary):
                    if common.context == "federated-project":
                        return stamp, self._federation(root, common, previous, stack)
                    return stamp, self._source(root, common, resolve_engineering(common), previous, options)
            except (OSError, Problem) as exc:
                return stamp, type(exc).__name__, str(exc) if isinstance(exc, Problem) else None

    def _federation(self, root, common, previous, stack):
        declarations = common.document["sources"]
        sources = {key: SourceInput(key) for key in declarations}
        bindings = admit(root, declarations, sources, Evaluation(), stack)
        budget = Budget(fs.TOTAL_LIMIT - common.bytes_used, fs.FILE_COUNT)
        observed = []
        for key, source in sources.items():
            if key not in bindings:
                observed.append((key, source.reason))
                continue
            binding = bindings[key]
            config = _stamp(binding.root, CONFIG_PATH)
            try:
                load_member(binding, source, budget)
                options = resolve_member_portal_options(source.common)
                detail = self._source(binding.root, source.common, source.config, previous, options)
            except (OSError, Problem) as exc:
                detail = type(exc).__name__, str(exc) if isinstance(exc, Problem) else None
            observed.append((key, binding.ancestors[-1], config, detail))
        return tuple(observed)

    def _source(self, root, common, engineering, previous, options):
        git = inspect(root, include_branch=common.context != "standalone")
        observed, rejected = {}, []
        paths = fs.discover(
            root, engineering.includes, git.eligible, git.nested, lambda *item: rejected.append(item),
            observe=observed.__setitem__,
        )
        resources = options["resources.include"]["value"]
        documents = set()
        for value in common.document.get("documents", ()):
            logical, fragment, reason = parse_reference(CONFIG_PATH, value)
            if reason is None and fragment is None:
                documents.add(logical)
        stamps = {}
        remaining = fs.TOTAL_LIMIT - common.bytes_used
        for path in paths:
            stamp = stamps[path] = _stamp(root, path)
            if not isinstance(stamp, tuple):
                continue
            size = stamp[2]
            if size > min(fs.FILE_LIMIT, remaining):
                continue
            remaining -= size
            key = root.identity(), path, stamp, tuple(engineering.source["namespaces"])
            selected = previous.get(key)
            if selected is None:
                selected = self._documents(root, path, engineering)
            self.declarations[key] = selected
            documents.update(selected)

        return (git.commit, git.branch, git.workspace, tuple(sorted(observed.items())), tuple(rejected),
                stamps, {path: _stamp(root, path) for path in documents | set(resources)})

    @staticmethod
    def _documents(root, path, engineering):
        try:
            raw = fs.read_input(root, path, fs.FILE_LIMIT)
            revision, records = envelope(parse(raw, path.endswith(".md")))
        except (OSError, Problem):
            return ()
        selected = set()
        for record in records:
            if structural_error(record, engineering.source["namespaces"], revision) is not None:
                continue
            for value in record.get("documents", ()):
                logical, _, reason = parse_reference(path, value)
                if reason is None:
                    selected.add(logical)
        return tuple(sorted(selected))
