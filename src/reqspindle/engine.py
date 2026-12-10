"""Coordinate the M2 validation and configuration-only pipelines."""

from contextlib import ExitStack
from pathlib import Path

from .configuration import resolve_configuration
from .decomposition import check_cycles
from .evaluation import DiscoveryOutcome, Evaluation, evaluate_resolved_stages, evaluate_stages
from .filesystem import TOTAL_LIMIT, discover, open_directory, read_input
from .git_source import inspect
from .graph import Collection, envelope
from .parsing import parse
from .policies import evaluate_policies
from .report import OPERATIONAL, Problem, location


def inspect_source(root, run):
    key = run.configuration.source["key"]
    try:
        git = inspect(root)
    except Problem as exc:
        run.add(str(exc), location(key, exc.path))
    except OSError:
        run.add("INPUT_UNREADABLE", location(key))
    else:
        return {"key": key, "commit": git.commit, "workspace": git.workspace}, git
    return None


def discover_paths(root, run, git):
    key = run.configuration.source["key"]
    rejected = False

    def reject(code, logical):
        nonlocal rejected
        rejected = True
        run.add(code, location(key, logical))

    try:
        paths = discover(root, run.configuration.includes, git.eligible, git.nested, reject)
    except Problem as exc:
        run.add(str(exc), location(key, exc.path))
        return DiscoveryOutcome("failure" if str(exc) in OPERATIONAL else "rejected")
    except OSError:
        run.add("INPUT_UNREADABLE", location(key))
        return DiscoveryOutcome("failure")
    if rejected:
        return DiscoveryOutcome("rejected")
    if not paths:
        run.add("NO_ARTIFACTS", location(key))
        return DiscoveryOutcome("rejected")
    return DiscoveryOutcome("usable", tuple(paths))


class StructuralCollection(Collection):
    def finding(self, code, loc, artifact_id, related=()):
        self.report.integrity = "invalid"
        self.report.add(code, loc, artifact_id, related)


def collect_graph(root, paths, run):
    config = run.configuration
    source = config.source
    used = config.bytes_used
    collection = StructuralCollection(run, source["namespaces"])
    for logical in paths:
        loc = location(source["key"], logical)
        try:
            raw = read_input(root, logical, TOTAL_LIMIT - used)
        except OSError:
            run.add("INPUT_UNREADABLE", loc)
            return None
        except Problem as exc:
            run.add(str(exc), loc)
            return None
        used += len(raw)
        run.files += 1
        try:
            records = envelope(parse(raw, logical.endswith(".md")))
        except Problem as exc:
            code = str(exc)
            if code == "INPUT_DEPTH_LIMIT":
                run.add(code, loc)
            else:
                collection.finding(code, loc, None)
        else:
            collection.add(records, loc)
    graph = collection.resolve()
    # A rejected artifact document can prevent completion without proving
    # a structural violation, for example when it exceeds YAML depth.
    return None if run.diagnostics else graph


def authorize(project, stack, run):
    try:
        canonical = Path(project).resolve(strict=True)
        return stack.enter_context(open_directory(canonical))
    except (OSError, RuntimeError):
        run.add("PROJECT_UNAVAILABLE")
    except Problem as exc:
        run.add(str(exc))
    return None


def inspect_policies(project):
    run = Evaluation()
    try:
        with ExitStack() as stack:
            root = authorize(project, stack, run)
            if root is not None:
                run.configuration = resolve_configuration(root, run)
    except Exception:
        run.add("INTERNAL_FAILURE")
    return run.snapshot()


def validate_project(project):
    run = Evaluation()
    try:
        with ExitStack() as stack:
            root = authorize(project, stack, run)
            if root is not None:
                evaluate_stages(run, root, resolve_configuration, inspect_source, discover_paths,
                                collect_graph, check_cycles, evaluate_policies)
    except Exception:
        # Cleanup failure after completed evaluation is a restitution failure:
        # retain completed policy state and use the fixed recovery diagnostic.
        if run.policy_results is not None:
            snapshot = run.snapshot()
            return snapshot, True
        run.add("INTERNAL_FAILURE")
    return run.snapshot(), False


def evaluate_resolved(root, resolved, run):
    """Evaluate once against the build's pre-resolved engineering configuration."""
    run.configuration = resolved
    evaluate_resolved_stages(run, root, inspect_source, discover_paths,
                             collect_graph, check_cycles, evaluate_policies)
    return run.snapshot()
