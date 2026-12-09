"""Run validation independently of CLI presentation."""

from pathlib import Path

from .filesystem import TOTAL_LIMIT, discover, open_directory, patterns, read_input
from .git_source import inspect
from .graph import Collection, envelope
from .parsing import parse
from .report import Problem, Report, location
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
