"""Admit declared roots and collect bounded, source-attributed input facts."""

from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
import os
from pathlib import Path

from . import filesystem as fs
from .configuration import CONFIG_PATH, CommonConfiguration, decode_common, resolve_engineering
from .evaluation import ResolvedConfiguration
from .git_source import prepare
from .graph import envelope
from .parsing import parse
from .report import OPERATIONAL, Problem, location

SHARED_LIMITS = {"INPUT_COUNT_LIMIT", "INPUT_TOTAL_LIMIT"}


@dataclass
class SourceInput:
    key: str
    outcome: str = "not_attempted"
    reason: str | None = None
    common: CommonConfiguration | None = None
    config: ResolvedConfiguration | None = None
    commit: str | None = None
    branch: str | None = None
    workspace: str = "unknown"
    workspace_reason: str | None = "not_attempted"
    records: list = field(default_factory=list)
    paths: tuple[str, ...] = ()
    artifact_count: int = 0
    policy_results: list | None = None
    waiver_usage: tuple | None = None


@dataclass
class FederationInput:
    common: CommonConfiguration
    sources: dict[str, SourceInput]
    observed_graph: dict | None = None
    edge_states: list = field(default_factory=list)
    dependencies: tuple = ()

    @property
    def complete(self):
        return all(source.outcome == "complete" for source in self.sources.values())


@dataclass
class RootBinding:
    literal: Path
    root: fs.Directory
    ancestors: tuple
    traversed: tuple

    def check(self):
        try:
            with ExitStack() as stack:
                _, _, traversed = fs.walk_directory(self.literal, stack)
                if traversed == self.traversed:
                    return
        except (OSError, Problem):
            pass
        raise Problem("INPUT_UNREADABLE")


@dataclass
class Budget:
    bytes_left: int
    files_left: int

    def read(self, root, path, **options):
        data = fs.read_input(root, path, self.bytes_left, **options)
        self.bytes_left -= len(data)
        return data


def failure(run, source, code, path=None):
    run.add(code, location(source.key, path))
    if source.outcome != "unavailable":
        source.outcome = "unavailable" if code in OPERATIONAL else "invalid_input"
        source.reason = code


def admit(root, declarations, sources, run, stack):
    bindings = {}
    lexical = {}
    for key, declared in sorted(declarations.items()):
        literal = root.path / declared
        normalized = Path(os.path.abspath(literal))
        lexical[key] = normalized
        if normalized == root.path:
            failure(run, sources[key], "CONFIG_INVALID", CONFIG_PATH)
            continue
        try:
            with ExitStack() as attempt:
                directory, ancestors, traversed = fs.walk_directory(literal, attempt)
                binding = RootBinding(literal, directory, ancestors, traversed)
                binding.check()
                stack.enter_context(attempt.pop_all())
                bindings[key] = binding
        except Problem as exc:
            code = "FEDERATION_ROOT_REDIRECTED" if str(exc) == "PATH_UNSAFE" else str(exc)
            failure(run, sources[key], code)
        except OSError:
            failure(run, sources[key], "PROJECT_UNAVAILABLE")

    by_path, by_identity = defaultdict(list), defaultdict(list)
    for key, path in lexical.items():
        by_path[path].append(key)
    for key, binding in bindings.items():
        by_identity[binding.ancestors[-1]].append(key)

    conflicts = defaultdict(set)
    for key, path in lexical.items():
        conflicts[key, "FEDERATION_ROOT_ALIAS"].update(by_path[path])
        for parent in path.parents:
            for other in by_path[parent]:
                conflicts[key, "FEDERATION_ROOT_OVERLAP"].add(other)
                conflicts[other, "FEDERATION_ROOT_OVERLAP"].add(key)
    for key, binding in bindings.items():
        conflicts[key, "FEDERATION_ROOT_ALIAS"].update(by_identity[binding.ancestors[-1]])
        for ancestor in binding.ancestors[:-1]:
            for other in by_identity[ancestor]:
                conflicts[key, "FEDERATION_ROOT_OVERLAP"].add(other)
                conflicts[other, "FEDERATION_ROOT_OVERLAP"].add(key)
    for (key, code), peers in sorted(conflicts.items()):
        peers.discard(key)
        if peers:
            source = sources[key]
            if source.outcome != "unavailable":
                source.outcome, source.reason = "invalid_input", code
            run.add(code, location(key), related=[location(peer) for peer in sorted(peers)])
            bindings.pop(key, None)
    return bindings


def load_member(binding, source, budget):
    binding.check()
    try:
        raw = budget.read(binding.root, CONFIG_PATH)
    except FileNotFoundError as exc:
        raise Problem("CONFIG_MISSING", CONFIG_PATH) from exc
    selected = decode_common(raw)
    if selected.context != "federated-source":
        raise Problem("CONFIG_INVALID", CONFIG_PATH)
    config = resolve_engineering(selected)
    if config.source["key"] != source.key:
        raise Problem("CONFIG_INVALID", CONFIG_PATH)
    source.common, source.config = selected, config


def collect_source(binding, source, budget, run):
    root = binding.root
    binding.check()
    with prepare(root) as git:
        source.commit, source.branch = git.commit, git.branch
        source.workspace_reason = "collection_incomplete"

        def rejected(code, path):
            failure(run, source, code, path)

        observed = {}

        def verify(path, identity):
            if observed.get(path) != identity:
                raise Problem("INPUT_UNREADABLE", path)

        paths = fs.discover(
            root, source.config.includes, git.eligible, git.nested, rejected,
            file_count=budget.files_left, observe=observed.__setitem__,
        )
        source.paths = tuple(paths)
        budget.files_left -= len(paths)
        reads_complete = source.outcome == "not_attempted"
        for path in paths:
            try:
                binding.check()
                raw = budget.read(
                    root, path, verify=verify,
                    capture=lambda data, info: git.capture(path, data, info),
                )
            except Problem as exc:
                if str(exc) in SHARED_LIMITS:
                    raise
                failure(run, source, str(exc), exc.path or path)
                reads_complete = False
                continue
            except OSError:
                failure(run, source, "INPUT_UNREADABLE", path)
                reads_complete = False
                continue
            run.files += 1
            try:
                version, records = envelope(parse(raw, path.endswith(".md")))
            except Problem as exc:
                failure(run, source, str(exc), path)
            else:
                source.records.append((path, version, records))
        binding.check()
        if reads_complete:
            workspace = git.finish(set(paths))
            binding.check()
            source.workspace = workspace
            source.workspace_reason = None
        if source.outcome == "not_attempted":
            source.outcome = "complete"


def collect_federation(root, common, run, stack, *, settings_only=False):
    """Use one budget across source configs and selected artifact inputs."""
    if common.context == "federated-project":
        declarations = common.document["sources"]
    else:
        entries = common.document["sources"]
        if len(entries) != 1 or not isinstance(entries[0], dict) or "key" not in entries[0]:
            raise Problem("CONFIG_INVALID", CONFIG_PATH)
        config = resolve_engineering(common)
        declarations = {config.source["key"]: "."}

    sources = {key: SourceInput(key) for key in sorted(declarations)}
    run.federation = FederationInput(common, sources)
    if common.context == "federated-project":
        bindings = admit(root, declarations, sources, run, stack)
    else:
        local, ancestors, traversed = fs.walk_directory(root.path, stack)
        if local.identity() != root.identity():
            raise Problem("INPUT_UNREADABLE")
        key = next(iter(sources))
        sources[key].common, sources[key].config = common, config
        bindings = {key: RootBinding(root.path, local, ancestors, traversed)}

    budget = Budget(fs.TOTAL_LIMIT - common.bytes_used, fs.FILE_COUNT)
    stopped = None
    for key, source in sources.items():
        if key not in bindings:
            continue
        if stopped:
            source.reason = source.workspace_reason = stopped
            continue
        try:
            if source.config is None:
                load_member(bindings[key], source, budget)
            if settings_only:
                source.outcome = "complete"
            else:
                collect_source(bindings[key], source, budget, run)
        except Problem as exc:
            code = str(exc)
            failure(run, source, code, exc.path)
            if code in SHARED_LIMITS:
                stopped = source.workspace_reason = code
        except OSError:
            failure(run, source, "INPUT_UNREADABLE")
        if source.workspace == "unknown" and source.reason:
            source.workspace_reason = source.reason
    return bindings
