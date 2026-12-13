"""Find an advisory identifier in the current configured files."""

from contextlib import ExitStack
from hashlib import sha256
import json
import re
import sys

from . import filesystem as fs
from .configuration import CONFIG_PATH, decode_common, resolve_engineering
from .graph import envelope
from .parsing import parse
from .report import Problem
from .schema import TYPES
from .transport import deliver

ENTRY_LIMIT = 100_000
INCLUDE_LIMIT = 256
SEGMENT_LIMIT = 32
EVENT_LIMIT = 100_000
TOTAL_EVENT_LIMIT = 2_000_000
REPORT_LIMIT = 65_536
NAMESPACE = re.compile(r"[A-Z][A-Z0-9]*")
PREFIXES = {kind: re.search(r"-([A-Z]+)-", pattern)[1] for kind, pattern in TYPES.items()}
ADVISORY = (
    "Candidate discovery uses only the current configured project files and does not reserve "
    "identifiers. IDs absent from those files may already exist elsewhere, including in other "
    "branches or historical revisions. Concurrent allocation is possible. Historical or global "
    "non-reuse is not guaranteed."
)
MESSAGES = {
    "INVALID_INPUT": (2, "Select a canonical artifact type and an authorized namespace."),
    "CURRENT_CONFIG_INVALID": (2, "Provide a supported engineering configuration in reqspindle.yaml."),
    "PROJECT_PATH_UNSAFE": (2, "Select an accessible project directory with safe ancestors."),
    "INPUT_IO_FAILED": (2, "A required directory or file could not be read."),
    "INPUT_PATH_UNSAFE": (1, "A required artifact path is unsafe."),
    "DECLARATION_UNRELIABLE": (1, "Repair the artifact encoding, syntax or envelope."),
    "LIMIT_EXCEEDED": (1, "The configured inspection exceeded a resource limit."),
    "OBSERVED_STATE_CHANGED": (1, "Project inputs changed during inspection. Retry after they stabilize."),
    "REPORT_FAILED": (2, "The candidate report could not be constructed or delivered."),
}


def increment(decimal):
    prefix = decimal.rstrip("9")
    if not prefix:
        return "1" + "0" * len(decimal)
    return prefix[:-1] + str(int(prefix[-1]) + 1) + "0" * (len(decimal) - len(prefix))


class Inspection:
    def __init__(self, project, kind, requested_namespace):
        self.project = project
        self.kind = kind if kind in TYPES else None
        self.requested_namespace = requested_namespace
        self.namespace = None
        self.maximum = None
        self.events = 0

    def charge_event(self):
        self.events += 1
        if self.events > TOTAL_EVENT_LIMIT:
            raise Problem("INPUT_EVENT_LIMIT")

    def read(self, root, path, remaining, observe):
        return fs.read_input(root, path, remaining, file_limit=fs.FILE_LIMIT,
                             check_git=False, observe=observe)

    def scan(self, expected=None, includes=None):
        identities = {}
        digests = {}
        rechecking = expected is not None
        parse_limits = {"event_limit": EVENT_LIMIT, "charge_event": self.charge_event}

        def observe(path, identity):
            if (path in identities and identities[path] != identity
                    or rechecking and expected[0].get(path) != identity):
                raise Problem("OBSERVED_STATE_CHANGED")
            identities[path] = identity

        def read(root, path, remaining):
            raw = self.read(root, path, remaining, observe)
            digest = sha256(raw).digest()
            if rechecking and expected[1].get(path) != digest:
                raise Problem("OBSERVED_STATE_CHANGED")
            digests[path] = digest
            return raw

        def reject(code, logical):
            raise Problem("INPUT_PATH_UNSAFE", logical)

        maximum = "0"
        with ExitStack() as stack:
            try:
                root = fs.anchor_directory(self.project, stack)
                identity = root.identity()
            except (Problem, FileNotFoundError, NotADirectoryError) as exc:
                code = "OBSERVED_STATE_CHANGED" if rechecking else "PROJECT_PATH_UNSAFE"
                raise Problem(code) from exc
            observe("", identity)
            try:
                config = read(root, CONFIG_PATH, fs.TOTAL_LIMIT)
                if not rechecking:
                    resolved = resolve_engineering(decode_common(config, **parse_limits))
                    includes = resolved.includes
            except FileNotFoundError as exc:
                code = "OBSERVED_STATE_CHANGED" if rechecking else "CURRENT_CONFIG_INVALID"
                raise Problem(code) from exc
            except Problem as exc:
                if str(exc).endswith("_LIMIT") or str(exc) in {
                    "OBSERVED_STATE_CHANGED", "INPUT_UNREADABLE"
                }:
                    raise
                code = "OBSERVED_STATE_CHANGED" if rechecking else "CURRENT_CONFIG_INVALID"
                raise Problem(code) from exc

            if not rechecking:
                if len(includes) > INCLUDE_LIMIT or any(len(parts) > SEGMENT_LIMIT for parts in includes):
                    raise Problem("INPUT_INCLUDE_LIMIT")
                namespaces = resolved.source["namespaces"]
                requested = self.requested_namespace
                if requested is None and len(namespaces) == 1:
                    requested = namespaces[0]
                if requested not in namespaces:
                    raise Problem("INVALID_INPUT")
                self.namespace = requested

            paths = fs.discover(root, includes, None, (), reject, check_git=False,
                                entry_limit=ENTRY_LIMIT, observe=observe)
            if rechecking and (set(paths) | {CONFIG_PATH}) != expected[1].keys():
                raise Problem("OBSERVED_STATE_CHANGED")

            remaining = fs.TOTAL_LIMIT - len(config)
            pattern = re.compile(TYPES[self.kind])
            for path in paths:
                if path == CONFIG_PATH:
                    raw = config
                else:
                    try:
                        raw = read(root, path, remaining)
                    except Problem as exc:
                        if str(exc) == "PATH_UNSAFE":
                            raise Problem("INPUT_PATH_UNSAFE", path) from exc
                        raise
                    except FileNotFoundError as exc:
                        if rechecking:
                            raise Problem("OBSERVED_STATE_CHANGED") from exc
                        raise
                    remaining -= len(raw)
                if rechecking:
                    continue
                try:
                    _, records = envelope(parse(raw, path.endswith(".md"), **parse_limits))
                except Problem as exc:
                    if str(exc).endswith("_LIMIT"):
                        raise
                    raise Problem("DECLARATION_UNRELIABLE", path) from exc
                for record in records:
                    identity = record.get("id") if isinstance(record, dict) else None
                    if (isinstance(identity, str) and identity.startswith(self.namespace + "-")
                            and pattern.fullmatch(identity)):
                        suffix = identity.rsplit("-", 1)[1].lstrip("0")
                        if (len(suffix), suffix) > (len(maximum), maximum):
                            maximum = suffix

        if rechecking and identities != expected[0]:
            raise Problem("OBSERVED_STATE_CHANGED")
        return (identities, digests), includes, maximum

    def inspect(self):
        if self.kind is None or (self.requested_namespace is not None
                                 and not NAMESPACE.fullmatch(self.requested_namespace)):
            raise Problem("INVALID_INPUT")
        expected, includes, maximum = self.scan()
        self.scan(expected, includes)
        self.maximum = maximum

    def report(self, reason=None, logical=None):
        code, message = MESSAGES[reason] if reason else (0, None)
        candidate = None
        if code == 0:
            suffix = increment(self.maximum).zfill(3)
            candidate = f"{self.namespace}-{PREFIXES[self.kind]}-{suffix}"
        if logical:
            message += f" ({logical})"
        return code, {
            "report_version": "0.1",
            "status": ("success", "incomplete", "failure")[code],
            "namespace": self.namespace,
            "artifact_type": self.kind,
            "candidate_id": candidate,
            "max_observed": self.maximum,
            "inspection": {
                "scope": "configured_project_files",
                "complete": self.maximum is not None,
            },
            "diagnostics": [{"code": reason, "message": message}] if reason else [],
            "advisory": ADVISORY,
        }


def json_bytes(report):
    return (json.dumps(report, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def bounded_json(report):
    data = json_bytes(report)
    if len(data) > REPORT_LIMIT and report["diagnostics"]:
        diagnostic = report["diagnostics"][0]
        diagnostic["message"] = MESSAGES[diagnostic["code"]][1]
        data = json_bytes(report)
    if len(data) > REPORT_LIMIT and report["diagnostics"] and (
        report["diagnostics"][0]["code"] == "REPORT_FAILED"
    ):
        for key in ("max_observed", "namespace"):
            if report[key] is not None and len(report[key]) > REPORT_LIMIT:
                report[key] = None
        data = json_bytes(report)
        for key in ("max_observed", "namespace"):
            if len(data) <= REPORT_LIMIT:
                break
            report[key] = None
            data = json_bytes(report)
    if len(data) > REPORT_LIMIT:
        raise Problem("REPORT_FAILED")
    return data


def text_bytes(report):
    print(f"Scope: {report['inspection']['scope']}", file=sys.stderr)
    for diagnostic in report["diagnostics"]:
        print(f"{diagnostic['code']}: {diagnostic['message']}", file=sys.stderr)
    print(report["advisory"], file=sys.stderr)
    return ((report["candidate_id"] + "\n").encode("utf-8")
            if report["candidate_id"] else b"")


def command(project, kind, namespace, output_format, write):
    inspection = Inspection(project, kind, namespace)

    def build():
        try:
            inspection.inspect()
        except Problem as exc:
            reason = str(exc)
            if reason.endswith("_LIMIT"):
                reason = "LIMIT_EXCEEDED"
            elif reason == "INPUT_UNREADABLE":
                reason = "INPUT_IO_FAILED"
            return inspection.report(reason, exc.path)
        except OSError:
            return inspection.report("INPUT_IO_FAILED")
        return inspection.report()

    def recover(transport_failed):
        source = Inspection(project, None, None) if transport_failed else inspection
        return source.report("REPORT_FAILED")

    def delivery_failed():
        print(f"REPORT_FAILED: {MESSAGES['REPORT_FAILED'][1]}", file=sys.stderr)

    encode = bounded_json if output_format == "json" else text_bytes
    return deliver(build, None, encode, write, recover_failure=recover,
                   on_failure=delivery_failed)
