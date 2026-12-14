"""WP1 stage doubles for RSP-TST-028 and RSP-TST-032."""

import pytest

from reqspindle.evaluation import (
    DiscoveryOutcome, Evaluation, ResolvedConfiguration, evaluate_stages,
)


@pytest.mark.parametrize(("fault", "integrity", "files", "codes"), [
    (None, "valid", 1, []),
    ("configuration", "not_evaluated", 0, ["CONFIG_INVALID"]),
    ("discovery", "not_evaluated", 0, ["PATH_UNSAFE"]),
    ("discovery_io", "not_evaluated", 0, ["PATH_UNSAFE", "INPUT_UNREADABLE"]),
    ("read", "invalid", 1, ["YAML_INVALID", "INPUT_UNREADABLE"]),
    ("cycle_detail", "invalid", 1, ["INTERNAL_FAILURE"]),
    ("hygiene", "valid", 1, ["CONFIG_INVALID", "INTERNAL_FAILURE"]),
])
def test_stage_commits(fault, integrity, files, codes):
    run = Evaluation()
    graph = {"artifacts": [], "incoming": {}}

    def config(root, state):
        if fault == "configuration":
            state.add("CONFIG_INVALID")
            return None
        return ResolvedConfiguration("Example", {}, [], 0, [], [])

    def git(root, state):
        return {"key": "test", "commit": "a" * 40, "workspace": "clean"}, object()

    def discover(root, state, git):
        if fault in ("discovery", "discovery_io"):
            state.add("PATH_UNSAFE")
            if fault == "discovery_io":
                state.add("INPUT_UNREADABLE")
                return DiscoveryOutcome("failure")
            return DiscoveryOutcome("rejected")
        return DiscoveryOutcome("usable", ("data.yaml",))

    def collect(root, paths, state):
        assert paths == ("data.yaml",)
        state.files += 1
        if fault == "read":
            state.integrity = "invalid"
            state.add("YAML_INVALID")
            state.add("INPUT_UNREADABLE")
            return None
        return graph

    def cycles(value, state):
        if fault == "cycle_detail":
            state.integrity = "invalid"
            raise RuntimeError
        return []

    def policies(value, state, coverage):
        if fault == "hygiene":
            # Use an existing diagnostic code as a stand-in for a reliable
            # detection until WP4 supplies policy diagnostics.
            state.add("CONFIG_INVALID")
            raise RuntimeError
        return [{"summary": {"passed": 1}}], (), ()

    evaluate_stages(run, None, config, git, discover, collect, cycles, policies)
    snapshot = run.snapshot()
    assert snapshot.integrity == integrity
    assert snapshot.files == files
    assert [item["code"] for item in snapshot.diagnostics] == codes
    assert snapshot.errors == len(codes)
    assert (snapshot.configuration is None) == (fault == "configuration")
    assert (snapshot.provenance is None) == (fault == "configuration")
    assert (snapshot.policy_results is not None) == (fault is None)
    assert (snapshot.graph is graph) == (integrity == "valid")
    assert snapshot.coverage == ({} if fault is None else None)
    assert snapshot.coverage_policy == (() if fault is None else None)
