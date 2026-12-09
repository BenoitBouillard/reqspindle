"""Report models and deterministic rendering."""

from dataclasses import dataclass, field
import heapq
from importlib.metadata import version
import json

OPERATIONAL = frozenset({
    "PROJECT_UNAVAILABLE", "INPUT_UNREADABLE", "GIT_UNAVAILABLE", "GIT_ROOT_INVALID",
    "GIT_HEAD_UNRESOLVED", "GIT_INSPECTION_FAILED", "INTERNAL_FAILURE",
})
MESSAGES = {
    "CONFIG_MISSING": "The project configuration is missing.",
    "CONFIG_INVALID": "The project configuration is invalid.",
    "CONFIG_VERSION_UNSUPPORTED": "The configuration version is unsupported.",
    "SOURCE_COUNT_UNSUPPORTED": "M1 supports exactly one source.",
    "PATH_UNSAFE": "A selected path is unsafe.",
    "NO_ARTIFACTS": "No eligible artifacts were found.",
    "INPUT_ENCODING_INVALID": "Input is not valid UTF-8 without a BOM.",
    "YAML_INVALID": "Input does not conform to the strict YAML profile.",
    "MARKDOWN_INVALID": "Markdown front matter is invalid.",
    "ARTIFACT_VERSION_UNSUPPORTED": "The artifact schema version is unsupported.",
    "ARTIFACT_SCHEMA_INVALID": "Artifact data does not conform to its schema.",
    "ARTIFACT_TYPE_UNKNOWN": "Artifact type is unknown.",
    "ARTIFACT_ID_INVALID": "Artifact identifier is invalid for its type.",
    "NAMESPACE_NOT_ALLOWED": "Artifact namespace is not admitted.",
    "DUPLICATE_ID": "Artifact identifier has multiple declarations.",
    "RELATION_TYPE_UNKNOWN": "Relationship type is unknown.",
    "RELATION_ENDPOINT_INVALID": "Relationship endpoint type is not allowed.",
    "RELATION_TARGET_MISSING": "Relationship target is missing.",
    "RELATION_TARGET_AMBIGUOUS": "Relationship target has multiple declarations.",
    "RELATION_TARGET_INVALID": "Relationship target is invalid.",
    "RELATION_SELF_LINK": "A relationship cannot target its own artifact.",
    "RELATION_DUPLICATE": "The relationship is authored more than once.",
    "RELATION_CARDINALITY_INVALID": "The artifact has an invalid number of required relationships.",
    "INPUT_FILE_LIMIT": "An input file exceeds the byte limit.",
    "INPUT_COUNT_LIMIT": "The collection exceeds the file count limit.",
    "INPUT_TOTAL_LIMIT": "The collection exceeds the total byte limit.",
    "INPUT_DEPTH_LIMIT": "The document exceeds the YAML depth limit.",
    "DIAGNOSTIC_LIMIT": "The report exceeds the diagnostic limit.",
    "PROJECT_UNAVAILABLE": "The project directory is unavailable.",
    "INPUT_UNREADABLE": "A project input could not be read.",
    "GIT_UNAVAILABLE": "A trusted Git executable is unavailable.",
    "GIT_ROOT_INVALID": "The project is not a supported Git worktree root.",
    "GIT_HEAD_UNRESOLVED": "The project HEAD does not identify a commit.",
    "GIT_INSPECTION_FAILED": "Git state could not be inspected safely.",
    "INTERNAL_FAILURE": "Validation could not complete.",
}


class Problem(Exception):
    """A validation or operational issue with a safe diagnostic code."""

    def __init__(self, code, path=None):
        super().__init__(code)
        self.path = path


def location(source, path=None):
    return {"source": source, "path": path} if source is not None or path is not None else None


def diagnostic_key(item):
    loc = item["location"] or {}
    return (
        loc.get("source") or "", loc.get("path") or "", item["artifact_id"] or "",
        item["code"], item["severity"], item["message"],
        tuple((loc["source"] or "", loc["path"] or "") for loc in item["related_locations"]),
    )


@dataclass
class Report:
    project: str | None = None
    sources: list = field(default_factory=list)
    files: int = 0
    artifacts: int = 0
    graph: dict | None = None
    _diagnostics: list = field(default_factory=list)
    _operational: bool = False
    _overflow: bool = False

    def add(self, code, loc=None, artifact_id=None, related=(), *, severity="error"):
        item = {
            "code": code, "severity": severity, "message": MESSAGES[code],
            "artifact_id": artifact_id, "location": loc, "related_locations": list(related),
        }
        self._operational |= code in OPERATIONAL
        self._diagnostics.append(item)
        if len(self._diagnostics) > 1000:
            self._overflow = True
            self._diagnostics = heapq.nsmallest(999, self._diagnostics, key=diagnostic_key)

    def finish(self):
        diagnostics = sorted(self._diagnostics, key=diagnostic_key)
        if self._overflow:
            diagnostics = diagnostics[:999]
            diagnostics.append({
                "code": "DIAGNOSTIC_LIMIT", "severity": "error",
                "message": MESSAGES["DIAGNOSTIC_LIMIT"], "artifact_id": None,
                "location": None, "related_locations": [],
            })
        code = 2 if self._operational else int(any(d["severity"] == "error" for d in diagnostics))
        return code, {
            "report_version": "0.1", "tool_version": version("reqspindle"),
            "status": ("success", "invalid", "failure")[code], "project": self.project,
            "sources": self.sources, "graph": self.graph if code == 0 else None,
            "summary": {
                "files": self.files, "artifacts": self.artifacts,
                "errors": sum(d["severity"] == "error" for d in diagnostics),
                "warnings": sum(d["severity"] == "warning" for d in diagnostics),
            },
            "diagnostics": diagnostics,
        }


def render_json(report):
    return (json.dumps(report, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def render_text(report):
    count = report["summary"]
    lines = [report["status"].capitalize() + " — "
             + f'{count["files"]} files, {count["artifacts"]} artifacts, '
             + f'{count["errors"]} errors, {count["warnings"]} warnings']
    for item in report["diagnostics"]:
        loc = item["location"] or {}
        place = loc.get("path") or loc.get("source")
        prefix = f"{place}: " if place else ""
        lines.append(f'{prefix}{item["code"]}: {item["message"]}')
    return "\n".join(lines) + "\n"
