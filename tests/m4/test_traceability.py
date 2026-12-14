"""Installed consultation and delivery checks for RSP-TST-222–225/230/231/234/241."""

import csv
import io
import json
from pathlib import Path
import subprocess
import sysconfig

import pytest

from conftest import commit
from reqspindle import traceability
from reqspindle.report import render_json

from test_authoring import REQ, bundle
from test_coverage import DIAMOND


def edge(kind, target):
    return {"type": kind, "target": "DEMO-" + target}


@pytest.fixture
def scope_project(project_factory):
    project = project_factory()
    for sample in (project / "artifacts").iterdir():
        sample.unlink()
    records = [dict(record) for record in DIAMOND]
    extras = {
        ("actor", "ACT-001"): [],
        ("use_case", "UC-001"): [edge("involves", "ACT-001")],
        ("component", "CMP-001"): [],
        ("interface", "IFC-001"): [edge("connects", "CMP-001")],
        ("risk", "RSK-001"): [],
        ("decision", "ADR-001"): [edge("documents", "REQ-003"), edge("documents", "CMP-001")],
    }
    for (kind, identity), relationships in extras.items():
        fields = {"severity": "low"} if kind == "risk" else (
            {"disposition": "proposed"} if kind == "decision" else {}
        )
        records.append(dict(REQ, type=kind, id="DEMO-" + identity,
                            relationships=relationships, **fields))
    for index, fields in [
        (1, [edge("addresses", "UC-001"), edge("allocated_to", "CMP-001")]),
        (2, [edge("addresses", "UC-001")]), (3, [edge("allocated_to", "IFC-001")]),
        (5, [edge("mitigates", "RSK-001")]),
    ]:
        records[index]["relationships"] = [*records[index]["relationships"], *fields]
    records[1].update(tags=["shared"], milestone="M4", title="\u2003\t=1+1")
    records[3].update(tags=["shared"], milestone="M4")
    (project / "artifacts" / "scope.yaml").write_text(bundle("0.2", *records))
    commit(project)
    return project


def run(project, *args):
    exe = Path(sysconfig.get_path("scripts")) / "reqspindle"
    return subprocess.run([exe, "traceability", "--project", project, *args], capture_output=True)


@pytest.mark.parametrize(("selector", "direct", "expanded"), [
    ("ACT-001", [2, 3], [2, 3, 4]), ("UC-001", [2, 3], [2, 3, 4]),
    ("REQ-001", [1], [1, 2, 3, 4, 7, 8]), ("CMP-001", [2], [2, 4]),
    ("IFC-001", [4], [4]), ("TST-002", [3, 4, 6], [3, 4, 6]),
    ("RSK-001", [6], [6]), ("ADR-001", [3], [3, 4]),
])
def test_eight_roots(scope_project, selector, direct, expanded):
    for flags, identities in (((), direct), (("--include-descendants",), expanded)):
        result = run(scope_project, "--id", "DEMO-" + selector, "--format", "json", *flags)
        assert result.returncode == 0, result.stderr
        assert result.stderr == b""
        data = json.loads(result.stdout)
        assert result.stdout == render_json(data)
        assert [row["id"] for row in data["requirements"]] == [
            f"DEMO-REQ-{identity:03d}" for identity in identities
        ]


@pytest.mark.parametrize("matrix", [traceability.TEST_MATRIX, traceability.ALLOCATION_MATRIX])
def test_export_formats_and_exact_population(scope_project, matrix):
    facets = ("--matrix", matrix, "--id", "DEMO-REQ-001", "--include-descendants",
              "--tag", "shared", "--tag", "shared", "--milestone", "M4")
    exported = run(scope_project, *facets, "--format", "json")
    assert exported.returncode == 0, exported.stderr
    assert run(scope_project, *facets, "--format", "json", "--coverage").stdout == exported.stdout
    document = json.loads(exported.stdout)
    assert document["scope"]["population"]["tag"] == ["shared"]
    assert document["scoped_coverage"]["assessed"] == document["scoped_coverage"]["covered"] == 2
    assert [row["id"] for row in document["requirements"]] == ["DEMO-REQ-002", "DEMO-REQ-004"]
    exported = run(scope_project, *facets, "--format", "csv")
    assert exported.returncode == 0, exported.stderr
    fields = list(csv.DictReader(io.StringIO(exported.stdout.decode(), newline="")))
    metadata = {k: v for k, v in document.items() if k != "requirements"}
    assert json.loads(fields[0]["metadata"]) == metadata
    assert fields[1]["requirement_title"] == "'\u2003\t=1+1"
    assert [(row["requirement_id"], row["target_id"]) for row in fields[1:]] == [
        (row["id"], target["id"]) for row in document["requirements"] for target in row["targets"]
    ]


def test_exit_partition_and_empty(scope_project):
    for opts, expected in [
        (("--id", "DEMO-REQ-899"), 1), (("--id", "DEMO-EXE-001"), 2),
        (("--id", "demo-REQ-001"), 2), (("--include-descendants",), 2),
        (("--milestone", "M3.2"), 2), (("--allocated-to", "DEMO-REQ-001"), 2),
    ]:
        result = run(scope_project, *opts)
        assert result.returncode == expected and not result.stdout and result.stderr
    empty = run(scope_project, "--namespace", "MISSING", "--format", "json")
    assert empty.returncode == 0 and not empty.stderr
    assert json.loads(empty.stdout)["requirements"] == []
    text = run(scope_project, "--namespace", "MISSING")
    assert b"No requirements" in text.stdout and b"Global coverage" not in text.stdout
    assert b"Global coverage" in run(scope_project, "--namespace", "MISSING", "--coverage").stdout


@pytest.mark.parametrize("fmt", ["json", "csv"])
@pytest.mark.parametrize("matrix", [traceability.TEST_MATRIX, traceability.ALLOCATION_MATRIX])
@pytest.mark.parametrize("fault", ["omit", "substitute"])
def test_last_target_fault_is_detected_before_stdout(scope_project, monkeypatch, fmt, matrix, fault):
    original_rows = traceability.Matrix.rows

    def corrupt(matrix_view, selected):
        for row, targets in original_rows(matrix_view, selected):
            targets = list(targets)
            assert targets
            if fault == "omit":
                targets.pop()
            else:
                targets[-1] = dict(targets[-1], title="substituted")
            yield row, iter(targets)

    monkeypatch.setattr(traceability.Matrix, "rows", corrupt)
    options = traceability_options(scope_project, fmt, matrix)
    written = io.BytesIO()
    errors = []
    code = traceability.command(options, traceability.cli_scope(options), written.write, errors.append)
    assert code == 2 and written.getvalue() == b""
    assert errors == ["Traceability output could not be delivered."]


def traceability_options(project, fmt, matrix=traceability.TEST_MATRIX):
    from argparse import Namespace

    return Namespace(project=project, format=fmt, matrix=matrix, coverage=None,
                     id="DEMO-REQ-004", include_descendants=False,
                     **dict.fromkeys(traceability.FACETS))


def test_short_writes_and_interruption(scope_project):
    options = traceability_options(scope_project, "json")
    scope = traceability.cli_scope(options)
    written = io.BytesIO()
    errors = []
    code = traceability.command(options, scope, lambda view: written.write(view[:13]), errors.append)
    assert code == 0 and not errors
    assert written.getvalue() == render_json(json.loads(written.getvalue()))

    prefix = io.BytesIO()

    def interrupt(view):
        if prefix.tell():
            raise BrokenPipeError
        return prefix.write(view[:13])

    code = traceability.command(options, scope, interrupt, errors.append)
    assert code == 2 and prefix.getvalue() == written.getvalue()[:13]
    with pytest.raises(json.JSONDecodeError):
        json.loads(prefix.getvalue())
