"""Federated query projection and complete, qualified traceability delivery."""

from collections import Counter
import csv
from importlib.metadata import version
import io
import json
from pathlib import Path
from tempfile import TemporaryFile, gettempdir
from types import SimpleNamespace

from .coverage import RequirementCoverage, aggregate
from .federated_graph import namespace
from .federated_report import source_report
from .report import render_json
from .schema import VERSIONED_SCHEMAS, validator
from .traceability import Matrix, SOURCE_MATRIX, TEST_MATRIX, checked_rows, compact, visible
from .transport import write_all

CSV_HEADER = (
    "traceability_version", "record", "scope", "outcome", "collection_complete", "projection",
    "coverage", "records", "requirement_id", "requirement_source", "target_id", "target_source",
    "relationship", "count", "details",
)
RESULT_LIMIT = 256 * 1024 * 1024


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


def matrix_rows(matrix, selected, authoritative):
    for row, targets in checked_rows(matrix.rows(selected), matrix.expected()):
        result = {**row, "source": matrix.owners[row["id"]]}
        result["targets"] = [{**target, "source": matrix.owners[target["id"]]} for target in targets]
        if not authoritative:
            for field in ("assessed", "direct_covered", "descendant_coverage", "target_count"):
                result[field] = None
        yield result


def query(snapshot, scope, matrix, coverage_requested):
    federation = snapshot.federation
    context = federation.common.context
    local = context == "federated-source"
    identity = scope["id"]
    incomplete = not federation.complete
    if (local or not incomplete) and snapshot.integrity != "valid":
        return (2 if snapshot.operational else 1), None

    graph = snapshot.graph or federation.observed_graph
    exists = graph is not None and any(row["record"]["id"] == identity for row in graph["artifacts"])
    external_id = local and identity is not None and namespace(identity) not in (
        next(iter(federation.sources.values())).config.source["namespaces"]
    )
    if identity is not None and not exists and not incomplete and not external_id:
        return 1, None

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
        return code, report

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
    else:
        key = "requirements" if authoritative else "observed_requirements"
        report[key] = list(matrix_rows(consultation, selected, authoritative))
    return code, report


def records(report):
    kind = report["matrix"]
    for row in report["source_pairs"] or ():
        yield ("source_pair", "", row["requirement_source"], "", row["test_source"],
               "verifies", row["count"], {})
    typed_edge = "verifies" if kind == TEST_MATRIX else "allocated_to"
    for row in report["requirements"] or report["observed_requirements"] or ():
        details = {key: value for key, value in row.items() if key != "targets"}
        if row["targets"]:
            for target in row["targets"]:
                yield ("relationship", row["id"], row["source"], target["id"], target["source"],
                       typed_edge, "", {"requirement": details, "target": target})
        else:
            yield ("requirement", row["id"], row["source"], "", "", "", "", details)


def render(spool, report, fmt):
    validator(VERSIONED_SCHEMAS["traceability", "0.2"]).validate(report)
    if fmt == "json":
        spool.write(render_json(report))
        return
    data = list(records(report))
    metadata = {k: v for k, v in report.items()
                if k not in {"requirements", "observed_requirements", "source_pairs"}}
    state = [
        report["context"], report["outcome"], str(report["collection_complete"]).lower(),
        report["projection"], report["coverage"],
    ]
    if fmt == "csv":
        class Encoder:
            def write(self, text):
                return spool.write(text.encode("utf-8"))

        row = csv.writer(Encoder(), quoting=csv.QUOTE_ALL, lineterminator="\n").writerow
        row(CSV_HEADER)
        row(["0.2", "metadata", *state, len(data), "", "", "", "", "", "", compact(metadata).decode("utf-8")])
        for kind, requirement, source, target, target_source, relation, count, details in data:
            row(["0.2", kind, *state, "", requirement, source, target, target_source,
                 relation, count, compact(details).decode("utf-8")])
        row(["0.2", "end", *state, len(data), "", "", "", "", "", "", ""])
        return

    def line(value):
        spool.write((visible(value) + "\n").encode("utf-8"))

    line("Traceability result 0.2")
    line(f"Scope {state[0]} | outcome {state[1]} | collection complete {state[2]} | "
         f"projection {state[3]} | coverage {state[4]} | rows {len(data)}")
    line("Metadata " + compact(metadata).decode("utf-8"))
    for entry in data:
        line("Row " + compact(entry).decode("utf-8"))
    line(f"End of traceability result (rows={len(data)})")


def verify_frame(spool, report, fmt):
    if not 0 < spool.tell() <= RESULT_LIMIT:
        raise ValueError("Traceability result exceeds the delivery limit")
    spool.seek(-1, 2)
    if spool.read(1) != b"\n":
        raise ValueError("Traceability result lacks a final terminator")
    spool.seek(0)
    if fmt == "json":
        decoded = json.load(spool)
        if decoded != report:
            raise ValueError("Traceability JSON changed during staging")
    elif fmt == "csv":
        stream = io.TextIOWrapper(spool, encoding="utf-8", newline="")
        limit = csv.field_size_limit(RESULT_LIMIT)
        try:
            reader = csv.reader(stream, strict=True)
            header, metadata = next(reader), next(reader)
            if tuple(header) != CSV_HEADER or len(metadata) != len(header) or metadata[1] != "metadata":
                raise ValueError("Traceability CSV metadata missing")
            count = int(metadata[7])
            if count != sum(1 for _ in records(report)):
                raise ValueError("Traceability CSV population changed")
            for _ in range(count):
                row = next(reader)
                if len(row) != len(header) or row[1] not in {"requirement", "relationship", "source_pair"}:
                    raise ValueError("Invalid traceability CSV row")
            end = next(reader)
            if (len(end) != len(header) or end[1] != "end" or end[7] != metadata[7]
                    or next(reader, None) is not None):
                raise ValueError("Traceability CSV end record missing")
        finally:
            stream.detach()
            csv.field_size_limit(limit)
    else:
        if spool.readline() != b"Traceability result 0.2\n":
            raise ValueError("Traceability text version missing")
        count = sum(1 for _ in records(report))
        lines = spool.readlines()
        if len(lines) != count + 3 or lines[-1] != f"End of traceability result (rows={count})\n".encode():
            raise ValueError("Traceability text end record missing")
    spool.seek(0)


def deliver_query(snapshot, options, scope, project, write, error, *, flush=lambda: None):
    scope = {**scope, "sources": sorted(set(getattr(options, "source", None) or ()))}
    if scope["sources"]:
        scope["kind"] = "filtered"
    code, report = query(snapshot, scope, options.matrix or TEST_MATRIX, options.coverage)
    if report is None:
        error("Traceability requires a valid engineering graph and a known artifact selection.")
        return code

    directory = Path(gettempdir()).resolve(strict=True)
    if directory.is_relative_to(project.resolve(strict=True)):
        raise ValueError("Spool directory is inside the project")
    with TemporaryFile(dir=directory) as spool:
        fmt = options.format or "text"
        render(spool, report, fmt)
        spool.flush()
        verify_frame(spool, report, fmt)
        while chunk := spool.read(1024 * 1024):
            write_all(write, chunk)
        flush()
    return code
