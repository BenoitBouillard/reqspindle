"""Federated query projection and complete, qualified traceability delivery."""

from collections import Counter
import csv
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryFile, gettempdir
from types import SimpleNamespace

from .coverage import RequirementCoverage, aggregate
from .federated_graph import namespace
from .federated_report import source_report
from .report import render_json
from .schema import VERSIONED_SCHEMAS, validator
from .traceability import (
    Matrix, SOURCE_MATRIX, TEST_MATRIX, checked_rows, compact, visible, write_json_rows,
)
from .transport import write_all

CSV_HEADER = (
    "traceability_version", "record", "scope", "outcome", "collection_complete", "projection",
    "coverage", "records", "requirement_id", "requirement_source", "target_id", "target_source",
    "relationship", "count", "details",
)
TRACE_SCHEMA = VERSIONED_SCHEMAS["traceability", "0.2"]
RESULT_SCHEMA = validator(TRACE_SCHEMA)
ROW_SCHEMA = validator({"$ref": TRACE_SCHEMA["$id"] + "#/properties/requirements/oneOf/0/items"})
TARGET_SCHEMA = validator({
    "$ref": TRACE_SCHEMA["$id"] + "#/properties/requirements/oneOf/0/items/properties/targets/items",
})


def observation_facts(graph):
    records = {row["record"]["id"]: row["record"] for row in graph["artifacts"]}
    for identity, requirement in records.items():
        if requirement["type"] != "requirement":
            continue
        tests = []
        for ref in graph["incoming"][identity]:
            source = records[ref["source"]]
            if source["relationships"][ref["edge_index"]]["type"] == "verifies":
                tests.append((source["id"], source["status"] == "approved"))
        yield identity, RequirementCoverage(requirement["status"], tuple(sorted(tests)), 0, (0, 0))


@dataclass(frozen=True)
class MatrixRows:
    matrix: Matrix
    selected: tuple
    authoritative: bool

    @property
    def key(self):
        return "requirements" if self.authoritative else "observed_requirements"

    def record_count(self):
        return sum(max(1, row["target_count"]) for row, _ in self.matrix.rows(self.selected))

    def targets(self, targets):
        for target in targets:
            owned = {**target, "source": self.matrix.owners[target["id"]]}
            TARGET_SCHEMA.validate(owned)
            yield owned

    def rows(self):
        for row, targets in checked_rows(self.matrix.rows(self.selected), self.matrix.expected()):
            result = {**row, "source": self.matrix.owners[row["id"]]}
            if not self.authoritative:
                for field in ("assessed", "direct_covered", "descendant_coverage", "target_count"):
                    result[field] = None
            ROW_SCHEMA.validate({**result, "targets": []})
            yield result, self.targets(targets)


def project_query(snapshot, scope, matrix, coverage_requested):
    federation = snapshot.federation
    context = federation.common.context
    local = context == "federated-source"
    identity = scope["id"]
    incomplete = not federation.complete
    if (local or not incomplete) and snapshot.integrity != "valid":
        return (2 if snapshot.operational else 1), None, None

    graph = snapshot.graph or federation.observed_graph
    exists = graph is not None and any(row["record"]["id"] == identity for row in graph["artifacts"])
    external_id = local and identity is not None and namespace(identity) not in (
        next(iter(federation.sources.values())).config.source["namespaces"]
    )
    if identity is not None and not exists and not incomplete and not external_id:
        return 1, None, None

    authoritative = not incomplete and not local
    outcome = "success"
    reason = None
    code = 0
    if incomplete:
        code = 2 if snapshot.operational else 1
        outcome = "collection_failed" if code == 2 else "collection_invalid"
        reason = "required_source_incomplete"
    elif local and (coverage_requested or matrix == SOURCE_MATRIX or external_id):
        code, outcome, reason = 1, "unavailable", "source_local_scope"

    projection = "unavailable"
    if authoritative:
        projection = "authoritative"
    elif graph is not None and matrix != SOURCE_MATRIX and (identity is None or exists):
        projection = "observed"
    report = {
        "traceability_version": "0.2", "tool_version": version("reqspindle"),
        "project": federation.common.document["project"], "context": context,
        "matrix": matrix, "outcome": outcome, "reason": reason, "collection_complete": not incomplete,
        "projection": projection, "coverage": "authoritative" if authoritative else "unavailable",
        "scope": scope, "sources": [source_report(source) for source in federation.sources.values()],
        "requirement_owners": list(scope["sources"] or federation.sources),
        "target_owners": list(federation.sources),
        "global_coverage": None, "scoped_coverage": None, "requirements": None,
        "observed_requirements": None, "source_pairs": None,
    }
    if projection == "unavailable":
        return code, report, None

    facts = snapshot.coverage if authoritative else dict(observation_facts(graph))
    consultation = Matrix(SimpleNamespace(graph=graph, coverage=facts),
                          TEST_MATRIX if matrix == SOURCE_MATRIX else matrix, scope)
    selected = consultation.selected()
    if authoritative:
        report["global_coverage"] = aggregate(facts.values())
        report["scoped_coverage"] = aggregate(facts[identity] for identity in selected)
    if matrix == SOURCE_MATRIX:
        pairs = Counter(
            (consultation.owners[identity], consultation.owners[test])
            for identity in selected for test, eligible in facts[identity].tests if eligible
        )
        report["source_pairs"] = [
            {"requirement_source": owner, "test_source": tester, "count": count}
            for (owner, tester), count in sorted(pairs.items())
        ]
        return code, report, None
    return code, report, MatrixRows(consultation, selected, authoritative)


def query(snapshot, scope, matrix, coverage_requested):
    code, report, rows = project_query(snapshot, scope, matrix, coverage_requested)
    if rows is not None:
        report[rows.key] = [{**row, "targets": list(targets)} for row, targets in rows.rows()]
    return code, report


def records(report, rows):
    for row in report["source_pairs"] or ():
        yield ("source_pair", "", row["requirement_source"], "", row["test_source"],
               "verifies", row["count"], {})
    if rows is None:
        return
    typed_edge = "verifies" if report["matrix"] == TEST_MATRIX else "allocated_to"
    for row, targets in rows.rows():
        found = False
        for target in targets:
            found = True
            yield ("relationship", row["id"], row["source"], target["id"], target["source"],
                   typed_edge, "", {"requirement": row, "target": target})
        if not found:
            yield ("requirement", row["id"], row["source"], "", "", "", "", row)


def render(spool, report, fmt, rows):
    def put(data):
        write_all(spool.write, data)

    envelope = report if rows is None else {**report, rows.key: []}
    RESULT_SCHEMA.validate(envelope)
    if fmt == "json":
        if rows is None:
            put(render_json(report))
        else:
            write_json_rows(put, report, rows.key, rows.rows())
        return

    expected = rows.record_count() if rows is not None else len(report["source_pairs"] or ())
    metadata = {k: v for k, v in report.items()
                if k not in {"requirements", "observed_requirements", "source_pairs"}}
    state = [
        report["context"], report["outcome"], str(report["collection_complete"]).lower(),
        report["projection"], report["coverage"],
    ]
    if fmt == "csv":
        class Encoder:
            def write(self, text):
                put(text.encode("utf-8"))

        row = csv.writer(Encoder(), quoting=csv.QUOTE_ALL, lineterminator="\n").writerow
        row(CSV_HEADER)
        row(["0.2", "metadata", *state, expected, "", "", "", "", "", "", compact(metadata).decode("utf-8")])
        actual = 0
        for kind, requirement, source, target, target_source, relation, count, details in records(report, rows):
            row(["0.2", kind, *state, "", requirement, source, target, target_source,
                 relation, count, compact(details).decode("utf-8")])
            actual += 1
        if actual != expected:
            raise ValueError("Incomplete matrix serialization")
        row(["0.2", "end", *state, actual, "", "", "", "", "", "", ""])
        return

    def line(value):
        put((visible(value) + "\n").encode("utf-8"))

    line("Traceability result 0.2")
    line(f"Scope {state[0]} | outcome {state[1]} | collection complete {state[2]} | "
         f"projection {state[3]} | coverage {state[4]} | rows {expected}")
    line("Metadata " + compact(metadata).decode("utf-8"))
    actual = 0
    for entry in records(report, rows):
        line("Row " + compact(entry).decode("utf-8"))
        actual += 1
    if actual != expected:
        raise ValueError("Incomplete matrix serialization")
    line(f"End of traceability result (rows={actual})")


def deliver_query(snapshot, options, scope, project, write, error, *, flush=lambda: None):
    scope = {**scope, "sources": sorted(set(getattr(options, "source", None) or ()))}
    if scope["sources"]:
        scope["kind"] = "filtered"
    code, report, rows = project_query(snapshot, scope, options.matrix or TEST_MATRIX, options.coverage)
    if report is None:
        error("Traceability requires a valid engineering graph and a known artifact selection.")
        return code

    directory = Path(gettempdir()).resolve(strict=True)
    if directory.is_relative_to(project.resolve(strict=True)):
        raise ValueError("Spool directory is inside the project")
    with TemporaryFile(dir=directory) as spool:
        fmt = options.format or "text"
        render(spool, report, fmt, rows)
        spool.flush()
        spool.seek(-1, 2)
        if spool.read(1) != b"\n":
            raise ValueError("Traceability result lacks a final terminator")
        spool.seek(0)
        while chunk := spool.read(1024 * 1024):
            write_all(write, chunk)
        flush()
    return code
