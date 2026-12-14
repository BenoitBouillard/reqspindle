"""Generate starter projects and maintain the three installed guides."""

from hashlib import sha256
from importlib.metadata import version
from importlib.resources import files
import json
from pathlib import Path
import re
import sys

import yaml

from .configuration import CONFIG_PATH, decode_common, read_common, resolve_engineering
from .git_source import authorize_init
from .managed_files import WriteTree, allowed_name
from .report import Problem

GUIDE_NAMES = ("agent-guide.md", "engineering-guide.md", "quick-start.md")
MANIFEST = "manifest.json"
GUIDE_PATH = ("docs", "reqspindle")
BUNDLES = (
    ("actors", "actors.yaml"), ("use-cases", "use-cases.yaml"),
    ("requirements", "requirements.yaml"), ("architecture", "components.yaml"),
    ("decisions", "decisions.yaml"), ("risks", "risks.yaml"),
    ("verification", "verification.yaml"), ("tests", "tests.yaml"), ("releases", "releases.yaml"),
)
EMPTY = b"schema_version: '0.1'\nartifacts: []\n"
PRODUCT_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:(?:a|b|rc)[0-9]+)?")
HASH = re.compile(r"[0-9a-f]{64}")
RECOVERY = "Inspect the reported paths and move partial output aside before retrying."
MANIFEST_RECOVERY = "Move the existing guides and manifest aside to preserve edits, then export again."
MESSAGES = {
    "DESTINATION_FORBIDDEN": "The destination overlaps a prohibited filesystem location.",
    "DESTINATION_EXISTS": "A generated output already exists. Move it aside to proceed.",
    "DESTINATION_CHANGED": "The destination or managed bytes changed during the operation.",
    "PATH_UNSAFE": "A destination path is unsafe or redirected.",
    "FILE_TOO_LARGE": "A managed file exceeds the supported inspection limit.",
    "INVALID_MANIFEST": f"The guide manifest is missing or invalid. {MANIFEST_RECOVERY}",
    "INVALID_LAYOUT": "Select a nonempty safe project-relative artifact directory.",
    "INVALID_CONFIG": "Supply a nonblank project name and a canonical namespace.",
    "GIT_ROOT_INVALID": "Select an ordinary Git worktree root.",
    "GIT_HEAD_UNRESOLVED": "Select a worktree with a resolvable commit or a genuine unborn branch.",
    "GIT_UNAVAILABLE": "Install Git and make it available on PATH.",
    "GIT_INSPECTION_FAILED": "The selected Git worktree could not be authorized.",
    "IO_FAILED": "A required filesystem operation failed.",
}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate manifest key")
        result[key] = value
    return result


def decode_manifest(raw):
    try:
        if not raw:
            raise ValueError("Missing manifest")
        manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
        if (not isinstance(manifest, dict) or set(manifest) != {"manifest_version", "guides"}
                or manifest["manifest_version"] != "0.1"
                or not isinstance(manifest["guides"], dict)
                or set(manifest["guides"]) != set(GUIDE_NAMES)):
            raise ValueError("Invalid manifest")
        guides = manifest["guides"]
        for entry in guides.values():
            if (not isinstance(entry, dict) or set(entry) != {"exported_version", "sha256"}
                    or not isinstance(entry["exported_version"], str)
                    or not PRODUCT_VERSION.fullmatch(entry["exported_version"])
                    or not isinstance(entry["sha256"], str)
                    or not HASH.fullmatch(entry["sha256"])):
                raise ValueError("Invalid manifest entry")
    except (ValueError, RecursionError) as exc:
        raise Problem("INVALID_MANIFEST") from exc
    return guides


def encode_manifest(guides):
    ordered = {
        name: {"exported_version": guides[name]["exported_version"], "sha256": guides[name]["sha256"]}
        for name in GUIDE_NAMES
    }
    return (json.dumps({"manifest_version": "0.1", "guides": ordered},
                       ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def installed_guides():
    package = files("reqspindle").joinpath("guides")
    data = {name: package.joinpath(name).read_bytes() for name in GUIDE_NAMES}
    installed = version("reqspindle")
    entries = {name: {"exported_version": installed, "sha256": sha256(raw).hexdigest()}
               for name, raw in data.items()}
    return data, entries


def starter_custom(path):
    if path is None:
        return None
    parts = tuple(path.split("/"))
    if any(not allowed_name(part) for part in parts):
        reason = "DESTINATION_FORBIDDEN" if any(p.casefold() == ".git" for p in parts) else "INVALID_LAYOUT"
        raise Problem(reason)
    return parts


def starter(project_name, namespace, custom):
    outputs = {}
    includes = []
    for dirname, basename in BUNDLES:
        parent = (*custom, dirname) if custom else (
            (dirname,) if dirname in {"tests", "releases"} else ("docs", dirname)
        )
        if (tuple(part.casefold() for part in parent[:2]) == GUIDE_PATH
                or parent[0].casefold() == CONFIG_PATH):
            raise Problem("DESTINATION_FORBIDDEN")
        outputs[(*parent, basename)] = EMPTY
        includes.extend("/".join((*parent, extension)) for extension in ("*.yaml", "*.md"))
    config = yaml.safe_dump({
        "config_version": "0.1",
        "project": project_name,
        "sources": [{"key": "project", "path": ".", "namespaces": [namespace],
                     "include": includes}],
    }, allow_unicode=True, sort_keys=False).encode("utf-8")
    try:
        resolve_engineering(decode_common(config))
    except Problem as exc:
        raise Problem("INVALID_CONFIG") from exc
    return {(CONFIG_PATH,): config, **outputs}


def problem_message(exc):
    if isinstance(exc, OSError):
        code, path = "IO_FAILED", None
    else:
        code, path = str(exc), exc.path
    message = MESSAGES.get(code, code)
    print(f"{message} ({path})" if path else message, file=sys.stderr)


def new_files(tree, outputs, emit, *, initializing=False):
    try:
        tree.preflight_new(outputs)
    except Problem as exc:
        problem_message(exc)
        refused = str(exc) == "DESTINATION_EXISTS" or (
            initializing and str(exc) in {"DESTINATION_FORBIDDEN", "PATH_UNSAFE"}
        )
        return 1 if refused else 2
    except OSError as exc:
        problem_message(exc)
        return 2

    completed = []
    for path, data in outputs.items():
        written = None

        def progress(size):
            nonlocal written
            written = size

        label = "/".join(path)
        try:
            tree.create(path, data, progress)
        except (Problem, OSError) as exc:
            problem_message(exc)
            print(f"Failed output {label}.", file=sys.stderr)
            if written is not None:
                print(f"Possibly incomplete {label} ({written} bytes written).", file=sys.stderr)
            print("Remaining " + ", ".join("/".join(p) for p in outputs if p not in completed),
                  file=sys.stderr)
            print(RECOVERY, file=sys.stderr)
            status = 2
            break
        completed.append(path)
    else:
        status = 0

    for directory in tree.created:
        emit(f"Created directory {directory}")
    for path in completed:
        emit(f"Created {'/'.join(path)}")
    return status


def initialize(project, name, namespace, custom, *, emit=print):
    try:
        outputs = starter(name, namespace, starter_custom(custom))
        tree = WriteTree(project, project=True)
        with tree.directory((), preflight=True) as root:
            if root is None:
                raise Problem("GIT_ROOT_INVALID")
            try:
                configured = read_common(root)
            except (OSError, Problem):
                configured = None
            if configured is not None and configured.context == "federated-project":
                raise Problem("INVALID_CONFIG", CONFIG_PATH)
            authorize_init(root)
        data, entries = installed_guides()
        outputs.update({(*GUIDE_PATH, key): raw for key, raw in data.items()})
        outputs[(*GUIDE_PATH, MANIFEST)] = encode_manifest(entries)
        return new_files(tree, outputs, emit, initializing=True)
    except (Problem, OSError) as exc:
        problem_message(exc)
        return 1 if str(exc) == "DESTINATION_FORBIDDEN" else 2


def classify(state, previous, installed):
    if state is None:
        return "missing"
    if state.digest != previous["sha256"]:
        return "modified"
    return "current" if previous == installed else "outdated"


def maintain_guides(tree, data, installed, emit, *, update, force):
    manifest_state, raw = tree.snapshot((MANIFEST,))
    entries = decode_manifest(raw)
    states = {name: tree.snapshot((name,))[0] for name in GUIDE_NAMES}
    outcomes = {name: classify(states[name], entries[name], installed[name]) for name in GUIDE_NAMES}
    if not update:
        for name, outcome in outcomes.items():
            emit(f"{name} {outcome}")
        return int(any(outcome != "current" for outcome in outcomes.values()))

    preserved = False
    for index, (name, outcome) in enumerate(outcomes.items()):
        if outcome == "current":
            emit(f"{name} unchanged")
            continue
        if outcome == "modified" and not force:
            emit(f"{name} preserved local edits")
            print(f"Local edits to {name} require manual reconciliation or explicit --force.",
                  file=sys.stderr)
            preserved = True
            continue
        installed_guide = None
        try:
            installed_guide = tree.managed_publish(
                (name,), data[name], states[name], MANIFEST, manifest_state,
            )
            entries[name] = installed[name]
            manifest_state = tree.managed_publish(
                (MANIFEST,), encode_manifest(entries), manifest_state, name, installed_guide,
            )
        except (Problem, OSError) as exc:
            problem_message(exc)
            if installed_guide is not None:
                print(f"{name} installed. Manifest recording did not complete.", file=sys.stderr)
            print("Remaining " + ", ".join(GUIDE_NAMES[index:]), file=sys.stderr)
            return 2
        action = {"missing": "restored", "outdated": "updated", "modified": "replaced local edits"}
        emit(f"{name} {action[outcome]}")
    return int(preserved)


def docs(destination, *, check, update, force, emit=print):
    try:
        tree = WriteTree(destination)
        data, installed = installed_guides()
        if check or update:
            return maintain_guides(tree, data, installed, emit, update=update, force=force)
        outputs = {(name,): raw for name, raw in data.items()}
        outputs[(MANIFEST,)] = encode_manifest(installed)
        return new_files(tree, outputs, emit)
    except (Problem, OSError) as exc:
        problem_message(exc)
        return 2
