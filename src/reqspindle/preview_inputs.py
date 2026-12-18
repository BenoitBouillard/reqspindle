"""Observe live-preview inputs through the same confined source rules as build."""

from contextlib import ExitStack
import stat

from . import filesystem as fs
from .configuration import CONFIG_PATH, read_common, resolve_engineering
from .documents import parse_reference
from .evaluation import Evaluation
from .federation import Budget, SourceInput, admit, load_member
from .git_source import inspect
from .graph import envelope, structural_error
from .parsing import parse
from .portal.options import PortalOverrides, resolve_portal_options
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


class PreviewInputs:
    def __init__(self, path):
        self.path = path
        self.declarations = {}

    def sample(self):
        previous, self.declarations = self.declarations, {}
        with ExitStack() as stack:
            try:
                root = fs.anchor_directory(self.path, stack)
            except (OSError, Problem) as exc:
                return type(exc).__name__
            stamp = (root.identity(), _stamp(root, CONFIG_PATH))
            try:
                common = read_common(root)
                if common.context != "federated-project":
                    return stamp, self._source(root, common, resolve_engineering(common), previous)
                sources = {key: SourceInput(key) for key in common.document["sources"]}
                bindings = admit(root, common.document["sources"], sources, Evaluation(), stack)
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
                        detail = self._source(binding.root, source.common, source.config, previous)
                    except (OSError, Problem) as exc:
                        detail = type(exc).__name__, str(exc) if isinstance(exc, Problem) else None
                    observed.append((key, binding.ancestors[-1], config, detail))
                return stamp, tuple(observed)
            except (OSError, Problem) as exc:
                return stamp, type(exc).__name__, str(exc) if isinstance(exc, Problem) else None

    def _source(self, root, common, engineering, previous):
        git = inspect(root, include_branch=common.context != "standalone")
        observed, rejected = {}, []
        paths = fs.discover(
            root, engineering.includes, git.eligible, git.nested, lambda *item: rejected.append(item),
            observe=observed.__setitem__,
        )
        options = resolve_portal_options(common, PortalOverrides())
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
