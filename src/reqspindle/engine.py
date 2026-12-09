"""Run validation independently of CLI presentation."""

from pathlib import Path

from .evaluation import DiscoveryOutcome
from .filesystem import TOTAL_LIMIT, discover, open_directory, patterns, read_input
from .git_source import inspect
from .graph import Collection, envelope
from .parsing import parse
from .report import OPERATIONAL, Problem, Report, location
from .schema import CONFIG

CONFIG_PATH = "reqspindle.yaml"


def configuration(root, report):
    raw = read_input(root, CONFIG_PATH, TOTAL_LIMIT)
    document = parse(raw)
    if not isinstance(document, dict) or not isinstance(document.get("config_version"), str):
        raise Problem("CONFIG_INVALID")
    if document["config_version"] != "0.1":
        raise Problem("CONFIG_VERSION_UNSUPPORTED")
    if not CONFIG.is_valid(document):
        raise Problem("CONFIG_INVALID")
    report.project = document["project"]
    sources = document["sources"]
    if len(sources) != 1:
        raise Problem("SOURCE_COUNT_UNSUPPORTED")
    source = sources[0]
    if source["path"] != ".":
        raise Problem("CONFIG_INVALID")
    return source, patterns(source["include"]), len(raw)


def collect(root, report):
    try:
        source, includes, used = configuration(root, report)
    except FileNotFoundError:
        report.add("CONFIG_MISSING", location(None, CONFIG_PATH))
        return
    except OSError:
        report.add("INPUT_UNREADABLE", location(None, CONFIG_PATH))
        return
    except Problem as exc:
        report.add(str(exc), location(None, CONFIG_PATH))
        return

    key = source["key"]
    discovery_errors = False

    def path_error(code, logical):
        nonlocal discovery_errors
        discovery_errors = True
        report.add(code, location(key, logical))

    try:
        git = inspect(root)
        report.sources.append({"key": key, "commit": git.commit, "workspace": git.workspace})
        selected = discover(root, includes, git.eligible, git.nested, path_error)
    except Problem as exc:
        report.add(str(exc), location(key, exc.path))
        return
    except OSError:
        report.add("INPUT_UNREADABLE", location(key))
        return
    if not selected:
        if not discovery_errors:
            report.add("NO_ARTIFACTS", location(key))
        return
    collection = Collection(report, source["namespaces"])
    for logical in selected:
        loc = location(key, logical)
        try:
            raw = read_input(root, logical, TOTAL_LIMIT - used)
            used += len(raw)
            report.files += 1
            collection.add(envelope(parse(raw, logical.endswith(".md"))), loc)
        except OSError:
            report.add("INPUT_UNREADABLE", loc)
            return
        except Problem as exc:
            code = str(exc)
            report.add(code, loc)
            if code in {"INPUT_FILE_LIMIT", "INPUT_TOTAL_LIMIT"}:
                return
    report.graph = collection.resolve()


def validate_project(project):
    report = Report()
    try:
        canonical = Path(project).resolve(strict=True)
        with open_directory(canonical) as root:
            collect(root, report)
    except (OSError, RuntimeError):
        report.add("PROJECT_UNAVAILABLE")
    except Problem as exc:
        report.add(str(exc))
    return report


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
