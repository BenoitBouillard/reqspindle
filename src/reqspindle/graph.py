"""Index structural declarations and resolve the M1 relationship vocabulary."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import re

from .report import Problem
from .schema import ARTIFACT_ID, ARTIFACT_VALIDATORS, TYPES

# Version 0.1, docs/architecture/traceability.md.
ENDPOINTS = {
    "involves": ("use_case", {"actor"}),
    "addresses": ("requirement", {"use_case"}),
    "derives_from": ("requirement", {"requirement"}),
    "allocated_to": ("requirement", {"component", "interface"}),
    "connects": ("interface", {"component"}),
    "verifies": ("test_case", {"requirement"}),
    "executes": ("test_execution", {"test_case"}),
    "documents": ("decision", {"requirement", "component", "interface"}),
    "mitigates": ("requirement", {"risk"}),
}


def envelope(document):
    if not isinstance(document, dict) or not isinstance(document.get("schema_version"), str):
        raise Problem("ARTIFACT_SCHEMA_INVALID")
    version = document["schema_version"]
    if version not in ARTIFACT_VALIDATORS:
        raise Problem("ARTIFACT_VERSION_UNSUPPORTED")
    records = document.get("artifacts")
    if set(document) != {"schema_version", "artifacts"} or not isinstance(records, list):
        raise Problem("ARTIFACT_SCHEMA_INVALID")
    return version, records


def structural_error(record, namespaces, version="0.1"):
    if not isinstance(record, dict) or not isinstance(record.get("type"), str):
        return "ARTIFACT_SCHEMA_INVALID"
    kind = record["type"]
    if kind not in TYPES:
        return "ARTIFACT_TYPE_UNKNOWN"
    identity = record.get("id")
    if not isinstance(identity, str) or not re.fullmatch(TYPES[kind], identity):
        return "ARTIFACT_ID_INVALID"
    if identity.split("-", 1)[0] not in namespaces:
        return "NAMESPACE_NOT_ALLOWED"
    if not ARTIFACT_VALIDATORS[version].is_valid(record):
        return "ARTIFACT_SCHEMA_INVALID"
    return None


@dataclass
class Declaration:
    record: dict
    location: dict
    valid: bool


class Collection:
    def __init__(self, report, namespaces):
        self.report = report
        self.namespaces = set(namespaces)
        self.index = defaultdict(list)

    def finding(self, code, loc, artifact_id, related=()):
        self.report.add(code, loc, artifact_id, related)

    def add(self, records, loc, version="0.1", *, namespaces=None):
        if namespaces is None:
            namespaces = self.namespaces
        for record in records:
            identity = record.get("id") if isinstance(record, dict) else None
            if not isinstance(identity, str) or not re.fullmatch(ARTIFACT_ID, identity):
                identity = None
            error = structural_error(record, namespaces, version)
            if identity is not None:
                self.index[identity].append(Declaration(record, loc, error is None))
            if error:
                self.finding(error, loc, identity)
            else:
                self.report.artifacts += 1

    def edge_source_error(self, identity, kind, relation, target):
        if relation not in ENDPOINTS:
            return "RELATION_TYPE_UNKNOWN"
        source_kind, _ = ENDPOINTS[relation]
        if kind != source_kind:
            return "RELATION_ENDPOINT_INVALID"
        if target == identity:
            return "RELATION_SELF_LINK"
        return None

    def edge_error(self, identity, kind, relation, target):
        error = self.edge_source_error(identity, kind, relation, target)
        if error:
            return error
        _, target_kinds = ENDPOINTS[relation]
        declarations = self.index.get(target, [])
        if not declarations:
            return "RELATION_TARGET_MISSING"
        if len(declarations) > 1:
            return "RELATION_TARGET_AMBIGUOUS"
        if not declarations[0].valid:
            return "RELATION_TARGET_INVALID"
        if declarations[0].record["type"] not in target_kinds:
            return "RELATION_ENDPOINT_INVALID"
        return None

    def edge_disposition(self, identity, kind, relation, target):
        error = self.edge_error(identity, kind, relation, target)
        return "resolved" if error is None else "invalid", error

    def resolve(self):
        artifacts = []
        incoming = {identity: [] for identity in sorted(self.index)}
        for identity in sorted(self.index):
            declarations = self.index[identity]
            decl = declarations[0]
            if len(declarations) > 1:
                self.finding("DUPLICATE_ID", decl.location, identity,
                                (other.location for other in declarations[1:]))
                continue
            if not decl.valid:
                continue
            record = decl.record
            edges = Counter((edge["type"], edge["target"]) for edge in record.get("relationships", []))
            retained = []
            for relation, target in sorted(edges):
                if edges[relation, target] > 1:
                    self.finding("RELATION_DUPLICATE", decl.location, identity)
                state, error = self.edge_disposition(identity, record["type"], relation, target)
                if error:
                    self.finding(error, decl.location, identity)
                if state == "resolved":
                    incoming[target].append({"source": identity, "edge_index": len(retained)})
                if state == "resolved" or self.retain_unresolved:
                    retained.append({"type": relation, "target": target})
            kind = record["type"]
            if ((kind == "test_case" and not any(rel == "verifies" for rel, _ in edges))
                or (kind == "test_execution" and sum(rel == "executes" for rel, _ in edges) != 1)):
                self.finding("RELATION_CARDINALITY_INVALID", decl.location, identity)
            if "relationships" in record:
                record = {**record, "relationships": retained}
            artifacts.append({"location": decl.location, "record": record})
        return {"artifacts": artifacts, "incoming": incoming}

    retain_unresolved = True
