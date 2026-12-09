"""WP3 discovery and decomposition checks for RSP-TST-024, 028 and 032."""

from types import SimpleNamespace

import pytest

from reqspindle import decomposition, engine
from reqspindle.evaluation import Evaluation, ResolvedConfiguration, evaluate_stages
from reqspindle.report import Problem


def graph(edges):
    ids = {identity: f"SYS-REQ-{identity:03}" for identity in edges}
    rows = []
    incoming = {identity: [] for identity in ids.values()}
    for identity, targets in sorted(edges.items()):
        source = ids[identity]
        rows.append({"location": {"source": "src", "path": f"{10000 - identity}.yaml"},
                     "record": {"id": source, "type": "requirement", "status": "obsolete",
                                "relationships": [{"type": "derives_from", "target": ids[target]}
                                                  for target in sorted(targets)]}})
        for index, target in enumerate(sorted(targets)):
            incoming[ids[target]].append({"source": source, "edge_index": index})
    return {"artifacts": rows, "incoming": incoming}


@pytest.mark.parametrize("interrupt", [False, True])
def test_scc_witness_and_invalidity_before_details(monkeypatch, interrupt):
    sample = graph({1: [2, 3], 2: [1, 3], 3: [1], 4: [2], 5: [6], 6: [5]})
    run = Evaluation()
    if interrupt:
        def fail(*args):
            raise RuntimeError
        monkeypatch.setattr(decomposition, "cycle_details", fail)
        with pytest.raises(RuntimeError):
            decomposition.check_cycles(sample, run)
        assert not run.diagnostics
    else:
        decomposition.check_cycles(sample, run)
        by_id = {item["artifact_id"]: item for item in run.diagnostics}
        assert set(by_id) == {"SYS-REQ-001", "SYS-REQ-005"}
        first = by_id["SYS-REQ-001"]
        assert first["location"]["path"] == "9999.yaml"
        assert first["details"]["cycle_example"] == ["SYS-REQ-001", "SYS-REQ-002", "SYS-REQ-001"]
        assert first["details"]["relationship_count"] == 5
    assert run.integrity == "invalid"


def test_deep_dag():
    run = Evaluation()
    decomposition.check_cycles(graph({n: [n + 1] if n < 1800 else [] for n in range(1, 1801)}), run)
    assert not run.diagnostics


@pytest.mark.parametrize("fault", ["path", "discovery_io", "read"])
def test_discovery_gate_and_retained_facts(monkeypatch, fault):
    run = Evaluation()
    config = ResolvedConfiguration("Example", {"key": "src", "namespaces": ["SYS"]},
                                   [["*.yaml"]], 0, [], [])
    mock_git = SimpleNamespace(eligible=(), nested=(), commit="a" * 40, workspace="clean")
    monkeypatch.setattr(engine, "inspect", lambda root: mock_git)

    def discover(root, includes, eligible, forbidden, on_error):
        if fault != "read":
            on_error("PATH_UNSAFE", "unsafe.yaml")
        if fault == "discovery_io":
            raise Problem("INPUT_UNREADABLE")
        return ["a.yaml", "b.yaml"]

    reads = []

    def read(root, logical, remaining):
        reads.append(logical)
        if logical == "b.yaml":
            raise Problem("INPUT_UNREADABLE")
        return b"duplicate: x\nduplicate: y\n"

    def unexpected(*args):
        pytest.fail("A dependent stage was called")

    monkeypatch.setattr(engine, "discover", discover)
    monkeypatch.setattr(engine, "read_input", read)
    evaluate_stages(run, None, lambda root, state: config, engine.inspect_source,
                    engine.discover_paths, engine.collect_graph, unexpected, unexpected)
    snapshot = run.snapshot()
    assert snapshot.provenance["commit"] == "a" * 40
    assert snapshot.configuration is config
    assert snapshot.policy_results is None
    if fault == "read":
        assert reads == ["a.yaml", "b.yaml"]
        assert snapshot.files == 1
        assert snapshot.integrity == "invalid"
        assert [item["code"] for item in snapshot.diagnostics] == ["YAML_INVALID", "INPUT_UNREADABLE"]
    else:
        assert reads == []
        assert snapshot.files == 0
        assert snapshot.integrity == "not_evaluated"
        assert [item["code"] for item in snapshot.diagnostics] == (
            ["PATH_UNSAFE", "INPUT_UNREADABLE"] if fault == "discovery_io" else ["PATH_UNSAFE"])
