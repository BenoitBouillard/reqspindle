"""Reuse unchanged assertions from the pinned M1 executable inventory."""

import importlib.util
from pathlib import Path
from unittest.mock import patch
import sys

import pytest

from conftest import cli, codes
from harness import payload
from reqspindle import engine, filesystem, report
from reqspindle.evaluation import Evaluation
from reqspindle.report import Problem
from reqspindle.restitution import validation_report


def load_regressions(relative, exclude):
    path = Path(__file__).resolve().parents[1] / relative
    name = "historical_" + path.stem
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    module.payload = lambda process, status: payload(process, "validate", status)
    return {name: test for name, test in vars(module).items()
            if name.startswith("test_") and name not in exclude}


globals().update(load_regressions("integration/test_local_input.py", {
    "test_overflow_preserves_diagnostic_order", "test_warning_only_report_is_success",
    "test_limit_boundaries_and_partial_counts", "test_discovery_eligibility_and_unique_paths",
}))
globals().update(load_regressions("acceptance/test_cli.py", {
    "test_normative_installed_reports", "test_all_types_have_no_future_policy",
}))


class UnitReportAdapter(Evaluation):
    def finish(self):
        return validation_report(self.snapshot())


# Keep the historical unit definitions intact while supplying the current
# diagnostic recorder at their single legacy report seam.
with patch.object(report, "Report", UnitReportAdapter, create=True):
    globals().update(load_regressions("unit/test_parsing.py", set()))


def test_all_types_and_cycle_successor(project_factory):
    project = project_factory("all-types")
    result = payload(cli(project), "validate", 0)
    records = [entry["record"] for entry in result["graph"]["artifacts"]]
    assert len(records) == 11 and len({record["type"] for record in records}) == 10
    assert sum(len(record.get("relationships", [])) for record in records) == 12
    expected_incoming = {record["id"]: [] for record in records}
    for record in records:
        for index, edge in enumerate(record.get("relationships", [])):
            expected_incoming[edge["target"]].append({"source": record["id"], "edge_index": index})
    assert result["graph"]["incoming"] == expected_incoming
    risk = next(record for record in records if record["id"] == "ALL-RSK-001")
    assert risk == {
        "id": "ALL-RSK-001",
        "type": "risk",
        "title": "Readiness is ambiguous",
        "status": "obsolete",
        "description": "Retired after the readiness workflow changed. Kept for historical traceability.",
        "severity": "low",
    }
    assert expected_incoming[risk["id"]] == [{"source": "ALL-REQ-001", "edge_index": 3}]
    file = project / "artifacts/catalogue.yaml"
    text = file.read_text(encoding="utf-8").replace(
        "      - {type: addresses, target: ALL-UC-001}",
        "      - {type: addresses, target: ALL-UC-001}\n"
        "      - {type: derives_from, target: ALL-REQ-002}",
    )
    file.write_text(text, encoding="utf-8")
    cycle = payload(cli(project), "validate", 1)
    assert cycle["summary"]["artifacts"] == 11
    assert cycle["integrity"] == "invalid" and cycle["graph"] is None
    assert codes(cycle) == ["DECOMPOSITION_CYCLE"]


def test_limit_boundaries_and_partial_counts(project_factory, monkeypatch):
    project = project_factory()
    with filesystem.open_directory(project) as directory:
        path = project / "limit"
        with path.open("wb") as file:
            file.truncate(5 * 1024 * 1024)
        assert len(filesystem.read_input(directory, "limit", 5 * 1024 * 1024)) == 5 * 1024 * 1024
        with pytest.raises(Problem, match="INPUT_TOTAL_LIMIT"):
            filesystem.read_input(directory, "limit", 5 * 1024 * 1024 - 1)
        with path.open("ab") as file:
            file.write(b"x")
        with pytest.raises(Problem, match="INPUT_FILE_LIMIT"):
            filesystem.read_input(directory, "limit", 1)

    def evaluate():
        snapshot, cleanup_failed = engine.validate_project(project)
        assert not cleanup_failed
        return validation_report(snapshot)

    assert filesystem.FILE_COUNT == 10_000 and engine.TOTAL_LIMIT == 100 * 1024 * 1024
    monkeypatch.setattr(filesystem, "FILE_COUNT", 2)
    assert evaluate()[0] == 0
    (project / "artifacts/excess.yaml").write_bytes(b"not valid: [")
    code, data = evaluate()
    assert code == 1 and codes(data) == ["INPUT_COUNT_LIMIT"] and data["summary"]["files"] == 0
    assert data["integrity"] == "not_evaluated"
    (project / "artifacts/excess.yaml").unlink()
    inputs = [project / "reqspindle.yaml", *sorted((project / "artifacts").iterdir())]
    size = sum(path.stat().st_size for path in inputs)
    monkeypatch.setattr(engine, "TOTAL_LIMIT", size)
    assert evaluate()[0] == 0
    monkeypatch.setattr(engine, "TOTAL_LIMIT", size - 1)
    code, data = evaluate()
    assert code == 1 and codes(data) == ["INPUT_TOTAL_LIMIT"] and data["summary"]["files"] == 1
    assert data["integrity"] == "not_evaluated"

    config = project / "reqspindle.yaml"
    with config.open("a", encoding="utf-8") as file:
        file.write("limits: {artifact_files: 3}\n")
    code, data = evaluate()
    assert code == 1 and codes(data) == ["CONFIG_INVALID"]
