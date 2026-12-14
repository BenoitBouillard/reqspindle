"""Controlled checks for the Git inspection and input budget boundary."""

from contextlib import ExitStack, contextmanager
import shutil

import pytest
import yaml

from conftest import commit, git
from reqspindle import federation, filesystem as fs, git_source
from reqspindle.configuration import read_common
from reqspindle.evaluation import Evaluation

EMPTY = b"schema_version: '0.1'\nartifacts: []\n"


@pytest.fixture
def roots(tmp_path, project_factory):
    integration = tmp_path / "integration"
    integration.mkdir()
    declared = {}
    members = {}
    for key in ("first", "second", "third"):
        root = project_factory(name=key, committed=False)
        (root / "records").mkdir()
        (root / "records" / "selected.yaml").write_bytes(EMPTY)
        (root / "reqspindle.yaml").write_text(yaml.safe_dump({
            "config_version": "0.4", "context": "federated-source", "project": key,
            "sources": [{"key": key, "path": ".", "namespaces": [key.upper()],
                         "include": ["records/*.yaml"]}],
        }))
        (root / ".gitignore").write_text("records/ignored.yaml\n")
        commit(root)
        (root / "records" / "ignored.yaml").write_bytes(b"invalid")
        declared[key] = "../" + key
        members[key] = root
    (integration / "reqspindle.yaml").write_text(yaml.safe_dump({
        "config_version": "0.4", "context": "federated-project", "project": "Budget probe",
        "sources": declared,
    }))
    return integration, members


def collect(integration):
    run = Evaluation()
    with ExitStack() as stack:
        root = fs.anchor_directory(integration, stack)
        federation.collect_federation(root, read_common(root), run, stack)
    return run


@pytest.fixture
def selected_reads(monkeypatch):
    reads = []
    original = fs.Directory.file

    class Stream:
        def __init__(self, stream, path):
            self.stream = stream
            self.path = path

        def fileno(self):
            return self.stream.fileno()

        def read(self, size):
            reads.append(self.path)
            return self.stream.read(size)

    @contextmanager
    def observe(directory, name):
        with original(directory, name) as (stream, info):
            path = directory.path / name
            yield (Stream(stream, path) if path.parent.name == "records" else stream), info

    monkeypatch.setattr(fs.Directory, "file", observe)
    return reads


@pytest.mark.parametrize("limit", ["count", "bytes"])
def test_shared_limit_stops_selected_reads(roots, monkeypatch, selected_reads, limit):
    """RSP-TST-249/262: no selected content read before aggregate admission."""
    integration, members = roots
    if limit == "count":
        monkeypatch.setattr(fs, "FILE_COUNT", 1)
        code = "INPUT_COUNT_LIMIT"
    else:
        config_bytes = sum((p / "reqspindle.yaml").stat().st_size
                           for p in (integration, members["first"], members["second"]))
        monkeypatch.setattr(fs, "TOTAL_LIMIT", config_bytes + 2 * len(EMPTY) - 1)
        code = "INPUT_TOTAL_LIMIT"
    run = collect(integration)
    assert selected_reads == [members["first"] / "records" / "selected.yaml"]
    first, second, third = run.federation.sources.values()
    assert (first.outcome, first.workspace) == ("complete", "clean")
    assert (second.outcome, second.reason, second.workspace) == ("invalid_input", code, "unknown")
    assert (third.outcome, third.reason) == ("not_attempted", code)
    assert third.common is None
    assert [row["code"] for row in run.diagnostics] == [code]
    assert not run.snapshot().operational


def test_independent_failure_and_shared_limit(roots, monkeypatch, selected_reads):
    """RSP-TST-262/263: isolated admission failure retains operational precedence."""
    integration, members = roots
    shutil.rmtree(members["first"])
    (members["second"] / "records" / "extra.yaml").write_bytes(EMPTY)
    monkeypatch.setattr(fs, "FILE_COUNT", 1)
    run = collect(integration)
    assert selected_reads == []
    assert [source.outcome for source in run.federation.sources.values()] == [
        "unavailable", "invalid_input", "not_attempted",
    ]
    assert [item["code"] for item in run.diagnostics] == ["PROJECT_UNAVAILABLE", "INPUT_COUNT_LIMIT"]
    assert run.snapshot().operational


def test_eligibility_cleanliness_and_offline_isolation(roots, monkeypatch, selected_reads):
    """RSP-TST-248/261: compare with released inspection on clean and dirty roots."""
    integration, members = roots
    second = members["second"]
    (second / "records" / "selected.yaml").write_bytes(EMPTY + b"\n")
    (second / "records" / "untracked.yaml").write_bytes(EMPTY)
    git(second, "checkout", "--detach")
    before = {key: (git(path, "rev-parse", "HEAD"), (path / ".git/index").read_bytes(),
                    (path / "records/selected.yaml").read_bytes())
              for key, path in members.items()}
    original = git_source.subprocess.run

    def isolated(argv, *, cwd, env, **options):
        for root in members.values():
            assert not cwd.is_relative_to(root)
            assert all(str(root) not in str(arg) for arg in argv)
        assert env["GIT_ALLOW_PROTOCOL"] == ""
        assert env["GIT_NO_LAZY_FETCH"] == "1"
        return original(argv, cwd=cwd, env=env, **options)

    with monkeypatch.context() as scoped:
        scoped.setattr(git_source.subprocess, "run", isolated)
        run = collect(integration)
    assert len(selected_reads) == 4
    for key, source in run.federation.sources.items():
        path = members[key]
        with ExitStack() as stack:
            released = git_source.inspect(fs.anchor_directory(path, stack))
        assert source.outcome == "complete"
        assert (source.commit, source.workspace) == (released.commit, released.workspace)
        assert source.paths == tuple(sorted(p for p in released.eligible if p.startswith("records/")))
        assert (source.branch is None) == (key == "second")
        assert before[key] == (git(path, "rev-parse", "HEAD"), (path / ".git/index").read_bytes(),
                               (path / "records/selected.yaml").read_bytes())


def test_root_substitution_before_artifact_read(roots, monkeypatch, selected_reads):
    """RSP-TST-247/249: an admitted root cannot be replaced before bounded reads."""
    integration, members = roots
    first = members["first"]
    original = fs.discover

    def substitute(root, *args, **kwargs):
        paths = original(root, *args, **kwargs)
        if root.path == first:
            first.rename(first.with_name("displaced"))
            first.mkdir()
        return paths

    monkeypatch.setattr(fs, "discover", substitute)
    run = collect(integration)
    assert run.federation.sources["first"].outcome == "unavailable"
    assert run.federation.sources["first"].workspace == "unknown"
    assert selected_reads == [members[key] / "records/selected.yaml" for key in ("second", "third")]


def write_requirements(root, records):
    (root / "records/selected.yaml").write_text(yaml.safe_dump({
        "schema_version": "0.1", "artifacts": records,
    }))


def requirement(identity, *, relationships=None):
    record = {
        "id": identity, "type": "requirement", "title": identity,
        "description": "Fixture requirement.", "status": "approved",
    }
    if relationships:
        record["relationships"] = relationships
    return record


def test_cross_source_resolution_and_open_ownership(roots):
    from reqspindle.engine import validate_project

    integration, members = roots
    source = requirement("FIRST-REQ-001", relationships=[
        {"type": "derives_from", "target": "SECOND-REQ-001"},
    ])
    write_requirements(members["first"], [source])
    write_requirements(members["second"], [requirement("SECOND-REQ-001")])
    complete, _ = validate_project(integration)
    assert complete.integrity == "valid"
    assert complete.federation.dependencies == (("first", "second"),)
    assert complete.graph["incoming"]["SECOND-REQ-001"] == [
        {"source": "FIRST-REQ-001", "edge_index": 0},
    ]

    local, _ = validate_project(members["first"])
    assert local.integrity == "valid"
    assert local.coverage is None
    assert [edge["state"] for edge in local.federation.edge_states] == ["external"]
    policy = next(row for row in local.federation.sources["first"].policy_results
                  if row["rule"] == "APPROVED_REQUIREMENT_FROM_UNAPPROVED")
    assert policy["unevaluated"]["intrinsic"] == 1

    write_requirements(members["second"], [])
    (members["third"] / "records/selected.yaml").write_bytes(b"malformed:")
    invalid, _ = validate_project(integration)
    assert "RELATION_TARGET_MISSING" in {row["code"] for row in invalid.diagnostics}
    assert invalid.graph is None

    shutil.rmtree(members["third"])
    partial, _ = validate_project(integration)
    assert [edge["state"] for edge in partial.federation.edge_states] == ["unavailable"]
    assert "RELATION_TARGET_MISSING" not in {row["code"] for row in partial.diagnostics}
    assert partial.operational


def test_duplicate_and_owner_errors_survive_incomplete_graph(roots):
    from reqspindle.engine import validate_project

    integration, members = roots
    shared = requirement("FIRST-REQ-001")
    write_requirements(members["first"], [shared])
    write_requirements(members["second"], [shared])
    shutil.rmtree(members["third"])
    snapshot, _ = validate_project(integration)
    by_code = {row["code"]: row for row in snapshot.diagnostics}
    assert by_code["NAMESPACE_NOT_ALLOWED"]["location"]["source"] == "second"
    duplicate = by_code["DUPLICATE_ID"]
    assert duplicate["location"]["source"] == "first"
    assert [loc["source"] for loc in duplicate["related_locations"]] == ["second"]
    assert snapshot.integrity == "invalid"
    assert snapshot.graph is None
    assert all(source.policy_results is None for source in snapshot.federation.sources.values())


def test_federated_wire_versions_and_qualified_traceability(roots):
    import csv
    import io
    import json
    from pathlib import Path
    import subprocess
    import sys

    integration, members = roots
    source = requirement("FIRST-REQ-001", relationships=[
        {"type": "derives_from", "target": "SECOND-REQ-001"},
    ])
    write_requirements(members["first"], [source])
    write_requirements(members["second"], [requirement("SECOND-REQ-001")])

    def invoke(command, *args, project=integration, code=0, fmt="json"):
        result = subprocess.run(
            [sys.executable, "-m", "reqspindle", command, "--project", str(project), "--format", fmt, *args],
            cwd=Path(project).parent, capture_output=True,
        )
        assert result.returncode == code, (result.stdout, result.stderr)
        assert not result.stderr
        return json.loads(result.stdout) if fmt == "json" else result.stdout

    report = invoke("validate", "--source", "first")
    assert report["report_version"] == "0.4"
    assert report["graph_availability"] == "authoritative"
    assert report["selection"] == ["first"]
    assert report["dependencies"] == [{"source": "first", "target": "second"}]
    policies = invoke("policies", "--source", "second")
    assert policies["policies_version"] == "0.3"
    assert [row["key"] for row in policies["sources"]] == ["second"]
    assert "workspace" not in policies["sources"][0]

    result = invoke("traceability", "--source", "first")
    assert result["traceability_version"] == "0.2"
    assert result["projection"] == "authoritative"
    assert [row["id"] for row in result["requirements"]] == ["FIRST-REQ-001"]
    result = invoke("traceability", "--coverage", project=members["first"], code=1)
    assert result["projection"] == "observed"
    assert result["coverage"] == "unavailable"
    assert result["global_coverage"] is None

    shutil.rmtree(members["third"])
    raw = invoke("traceability", "--matrix", "source-verification", code=2, fmt="csv")
    assert raw.endswith(b"\n")
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True))
    assert [row[1] for row in rows] == ["record", "metadata", "end"]
    assert rows[-1][:8] == ["0.2", "end", "federated-project", "collection_failed",
                            "false", "unavailable", "unavailable", "0"]
