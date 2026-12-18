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


def test_publication_requires_complete_collection_independently_of_integrity(roots):
    from hashlib import sha256
    import json
    from reqspindle.build import BuildRequest, build_project
    from reqspindle.build_result import encode_result
    from reqspindle.portal.options import PortalOverrides

    integration, members = roots
    record = requirement("FIRST-REQ-001")
    write_requirements(members["first"], [record, record.copy()])
    commit(members["first"])

    def build(name, policy, expect, *, require_clean=True):
        data = bytearray()

        def write(chunk):
            data.extend(chunk)
            return len(chunk)

        code = build_project(
            BuildRequest(integration, PortalOverrides(name, policy, require_clean), gate_requested=True),
            write, encode=encode_result,
        )
        result = json.loads(data)
        assert code == expect, result
        assert result["generation"]["status"] == "verified"
        manifest = json.loads((integration / name / "manifest.json").read_bytes())
        assert manifest["manifest_version"] == "0.2"
        assert manifest["context"] == "federated-project"
        assert result["federation_config_sha256"] == sha256((integration / "reqspindle.yaml").read_bytes()).hexdigest()
        assert not list((integration / name / "artifacts").glob("*.html"))
        return result

    complete = build("complete", "diagnostic_allowed", 0)
    assert complete["collection_complete"] is True
    assert complete["publication"]["eligible"] is True
    assert complete["validation"]["integrity"] == "invalid"
    integrity = build("integrity", "integrity_valid", 1)
    assert integrity["publication"]["reasons"] == ["INTEGRITY_NOT_VALID"]
    shutil.rmtree(members["third"])
    incomplete = build("incomplete", "diagnostic_allowed", 1, require_clean=False)
    assert incomplete["collection_complete"] is False
    assert "COLLECTION_INCOMPLETE" in incomplete["publication"]["reasons"]


def test_full_portal_resource_ownership_and_publication_rehearsal(roots):
    from dataclasses import replace
    import hashlib
    import json
    from PIL import Image
    from reqspindle.build import BuildRequest, build_project
    from reqspindle.build_result import encode_result
    from reqspindle.portal.identity import route_for_artifact
    from reqspindle.portal.options import PortalOverrides
    from reqspindle.portal.publication import (
        AcceptedBaseline, PublicationAuthorization, verify_federated_publication,
    )

    integration, members = roots
    digest_of = {}

    for index, (key, root) in enumerate(members.items(), 1):
        config = root / "reqspindle.yaml"
        authored = yaml.safe_load(config.read_text())
        authored["sources"][0]["include"].append("records/*.md")
        if key != "third":
            authored["portal"] = {
                "source_links": {"file_url": f"https://{key}.example.invalid/{{revision}}/{{path}}"},
                "resources": {"include": [f"records/{key}.png"]},
            }
        config.write_text(yaml.safe_dump(authored))
        for filename in ("first.png", "second.png"):
            path = root / "records" / filename
            Image.new("RGB", (index, index + 1), color=(index, 0, 0)).save(path)
            digest_of[key, filename] = hashlib.sha256(path.read_bytes()).hexdigest()
        relations = [{"type": "derives_from", "target": "SECOND-REQ-001"}] if key == "first" else None
        header = yaml.safe_dump({
            "schema_version": "0.1", "artifacts": [requirement(f"{key.upper()}-REQ-001", relationships=relations)],
        })
        (root / "records" / "étude fixture.md").write_text(
            "---\n" + header + "---\n![first](first.png) ![second](second.png) "
            "![escaping](../../second/records/second.png)\n",
        )
        commit(root)

    def build(output):
        payload = bytearray()

        def collect_bytes(chunk):
            payload.extend(chunk)
            return len(chunk)

        code = build_project(
            BuildRequest(integration, PortalOverrides(output), gate_requested=True),
            collect_bytes, encode=encode_result,
        )
        result = json.loads(payload)
        assert code == 0, result
        return result

    first = build("first-build")
    out = integration / "first-build"
    manifest = json.loads((out / "manifest.json").read_bytes())
    proof = json.loads((out / "generation.json").read_bytes())
    rows = proof["input"]["graph"]["artifacts"]
    assert {row["record"]["id"] for row in rows} == {"FIRST-REQ-001", "SECOND-REQ-001", "THIRD-REQ-001"}
    assert all(row["location"]["path"] == "records/étude fixture.md" for row in rows)
    files = manifest["resources"]
    assert {(row["source"], row["path"], row["sha256"]) for row in files} == {
        (key, f"records/{key}.png", digest_of[key, f"{key}.png"]) for key in ("first", "second")
    }
    for key in ("first", "second", "third"):
        text = (out / route_for_artifact(f"{key.upper()}-REQ-001")).read_text()
        if key != "third":
            assert f"https://{key}.example.invalid/" in text
            assert "records/%C3%A9tude%20fixture.md" in text
            assert digest_of[key, f"{key}.png"] in text
        else:
            assert "example.invalid" not in text
        assert "Image omitted" in text

    acceptance = AcceptedBaseline(manifest["generation_id"], first["generation"]["manifest_digest"])
    authorization = PublicationAuthorization(
        acceptance, first["federation_config_sha256"], first["tool_version"],
        tuple((row["key"], row["commit"], row["branch"], row["workspace"]) for row in first["sources"]),
        tuple((row["source"], row["path"], row["sha256"]) for row in files), "test audience", "test destination",
    )
    config_path = integration / "reqspindle.yaml"
    original = config_path.read_bytes()
    with ExitStack() as stack:
        stage = fs.anchor_directory(out, stack)
        config = fs.anchor_directory(integration, stack)
        kwargs = {"audience": "test audience", "destination": "test destination"}
        verify_federated_publication(stage, config, first, acceptance, authorization, **kwargs)
        config_path.write_bytes(original + b"\n# authorization must bind exact bytes\n")
        second = build("second-build")
        assert second["generation"] == first["generation"]
        assert second["federation_config_sha256"] != first["federation_config_sha256"]
        with pytest.raises(ValueError, match="authorized bytes"):
            verify_federated_publication(stage, config, second, acceptance, authorization, **kwargs)
        renewed = replace(authorization, config_sha256=second["federation_config_sha256"])
        verify_federated_publication(stage, config, second, acceptance, renewed, **kwargs)
        git(integration, "init", "-q")
        for membership in ("untracked", "tracked"):
            config_path.write_bytes(original)
            if membership == "tracked":
                git(integration, "add", "reqspindle.yaml")
                git(integration, "-c", "user.name=ReqSpindle Tests", "-c",
                    "user.email=tests@example.invalid", "commit", "-qm", "Integration fixture")
            original_build = build(membership + "-original")
            assert original_build["generation"] == first["generation"]
            verify_federated_publication(stage, config, original_build, acceptance, authorization, **kwargs)
            config_path.write_bytes(original + b"\n# authorization must bind exact bytes\n")
            changed_build = build(membership + "-comment")
            assert changed_build["generation"] == original_build["generation"]
            with pytest.raises(ValueError, match="authorized bytes"):
                verify_federated_publication(stage, config, changed_build, acceptance, authorization, **kwargs)
            verify_federated_publication(stage, config, changed_build, acceptance, renewed, **kwargs)
        with pytest.raises(ValueError, match="Both trusted"):
            verify_federated_publication(stage, config, changed_build, None, renewed, **kwargs)
        wrong = replace(acceptance, manifest_digest="0" * 64)
        with pytest.raises(ValueError, match="differs from accepted"):
            verify_federated_publication(stage, config, changed_build, wrong,
                                         replace(renewed, baseline=wrong), **kwargs)

    local = bytearray()

    def collect_local(chunk):
        local.extend(chunk)
        return len(chunk)

    request = BuildRequest(members["first"], PortalOverrides(str(integration / "local")))
    assert build_project(request, collect_local, encode=encode_result) == 0
    result = json.loads(local)
    assert result["generation"]["status"] == "verified"
    assert result["publication"]["reasons"] == ["SOURCE_LOCAL_SCOPE"]


def candidate_fixture(integration, members):
    """Populate the approved system/server/firmware graph for query and browser checks."""
    def edge(kind, target):
        return {"type": kind, "target": target}

    def procedure(identity, status, *targets):
        return {
            "id": identity, "type": "test_case", "title": identity, "status": status,
            "description": "Fixture procedure.", "method": "automated", "level": "acceptance",
            "steps": ["Observe the result."], "expected": ["The result matches the requirement."],
            "relationships": [edge("verifies", identity) for identity in targets],
        }

    system, server, firmware = (members[key] for key in ("first", "second", "third"))
    for root, claim in ((system, ["SYS", "AUX"]), (server, ["SRV"]), (firmware, ["FW"])):
        p = root / "reqspindle.yaml"
        data = yaml.safe_load(p.read_text())
        data["sources"][0]["namespaces"] = claim
        p.write_text(yaml.safe_dump(data))
    write_requirements(system, [
        requirement("SYS-REQ-001", relationships=[edge("allocated_to", "SRV-CMP-001")]),
        requirement("SYS-REQ-002", relationships=[edge("derives_from", "SYS-REQ-001")]),
    ])
    write_requirements(server, [
        requirement("SRV-REQ-001"),
        {"id": "SRV-CMP-001", "type": "component", "title": "Server", "status": "approved",
         "description": "Fixture component."},
        procedure("SRV-TST-001", "approved", "SYS-REQ-001", "SRV-REQ-001"),
    ])
    write_requirements(firmware, [
        requirement("FW-REQ-001", relationships=[edge("derives_from", "SYS-REQ-001")]),
        procedure("FW-TST-001", "draft", "FW-REQ-001"),
    ])
    for root in members.values():
        commit(root)
    return integration


def test_source_pairs_and_authoritative_coverage(roots):
    from reqspindle.engine import validate_project
    from reqspindle.federated_trace import query
    from reqspindle.traceability import FACETS, SOURCE_MATRIX, TEST_MATRIX

    integration, members = roots
    candidate_fixture(integration, members)
    snapshot, _ = validate_project(integration)
    assert snapshot.integrity == "valid"
    assert snapshot.federation.dependencies == (("first", "second"), ("second", "first"), ("third", "first"))
    scope = {
        "kind": "complete", "id": None, "include_descendants": False,
        "population": {facet: [] for facet in FACETS}, "sources": [],
        "rows": {"status": [], "coverage": [], "search": None},
        "targets": {"status": [], "method": [], "level": [], "id": [], "type": []},
    }
    code, report = query(snapshot, scope, SOURCE_MATRIX, False)
    assert code == 0
    assert (report["global_coverage"]["covered"], report["global_coverage"]["assessed"]) == (2, 4)
    assert report["source_pairs"] == [
        {"requirement_source": "first", "test_source": "second", "count": 1},
        {"requirement_source": "second", "test_source": "second", "count": 1},
    ]
    assert snapshot.coverage["SYS-REQ-001"].descendants == (2, 0)
    scope.update(kind="filtered", id="SRV-TST-001", sources=["first"])
    _, report = query(snapshot, scope, TEST_MATRIX, False)
    assert [row["id"] for row in report["requirements"]] == ["SYS-REQ-001"]
    assert [(row["id"], row["source"]) for row in report["requirements"][0]["targets"]] == [
        ("SRV-TST-001", "second"),
    ]
    first, second = (members[key] for key in ("first", "second"))
    for root, claims in ((first, ["AUX"]), (second, ["SRV", "SYS"])):
        config = root / "reqspindle.yaml"
        authored = yaml.safe_load(config.read_text())
        authored["sources"][0]["namespaces"] = claims
        config.write_text(yaml.safe_dump(authored))
    moving = yaml.safe_load((first / "records/selected.yaml").read_text())["artifacts"]
    staying = yaml.safe_load((second / "records/selected.yaml").read_text())["artifacts"]
    write_requirements(first, [])
    write_requirements(second, [*staying, *moving])
    moved, _ = validate_project(integration)
    assert moved.integrity == "valid"
    assert [row["record"] for row in moved.graph["artifacts"]] == [
        row["record"] for row in snapshot.graph["artifacts"]
    ]
    assert moved.coverage == snapshot.coverage
    _, report = query(moved, scope, TEST_MATRIX, False)
    assert report["requirements"] == []


def test_qualified_traceability_interrupted_delivery(roots, monkeypatch):
    from argparse import Namespace
    from reqspindle import federated_trace
    from reqspindle.traceability import FACETS, cli_scope, command

    integration, members = roots
    shutil.rmtree(members["third"])
    options = Namespace(project=integration, id=None, include_descendants=False, source=None,
                        coverage=False, format="csv", matrix="source-verification",
                        **dict.fromkeys(FACETS))
    scope = cli_scope(options)
    received, stderr = bytearray(), []

    def interrupted(chunk):
        if received:
            raise OSError("controlled stdout interruption")
        received.extend(chunk[:96])
        return len(received)

    assert command(options, scope, interrupted, stderr.append) == 2
    assert len(received) == 96
    assert b'"end"' not in received
    assert stderr == ["Traceability output could not be delivered."]

    received.clear()
    stderr.clear()

    def short_write(chunk):
        written = min(len(chunk), 31)
        received.extend(chunk[:written])
        return written

    assert command(options, scope, short_write, stderr.append) == 2
    assert not stderr
    assert received.endswith(b"\n")
    assert b'"0.2","end","federated-project","collection_failed"' in received
    complete = bytes(received)
    original = federated_trace.deliver_query

    def failed_flush():
        raise OSError("controlled stdout flush failure")

    def injected(*args):
        return original(*args, flush=failed_flush)

    monkeypatch.setattr(federated_trace, "deliver_query", injected)
    received.clear()
    assert command(options, scope, short_write, stderr.append) == 2
    assert received == complete
    assert stderr == ["Traceability output could not be delivered."]


def test_per_file_limit_prevents_selected_content_read(roots, selected_reads):
    integration, members = roots
    with (members["first"] / "records/selected.yaml").open("r+b") as stream:
        stream.truncate(fs.FILE_LIMIT + 1)
    run = collect(integration)
    assert selected_reads == [members[key] / "records/selected.yaml" for key in ("second", "third")]
    first = run.federation.sources["first"]
    assert (first.outcome, first.workspace, first.reason) == ("invalid_input", "unknown", "INPUT_FILE_LIMIT")
    assert not run.snapshot().operational


def test_independent_alias_admission_and_config_only_discovery(roots, monkeypatch, selected_reads):
    from reqspindle.engine import inspect_policies

    integration, members = roots
    path = integration / "reqspindle.yaml"
    document = yaml.safe_load(path.read_text())
    document["sources"]["alias"] = "../first"
    path.write_text(yaml.safe_dump(document))
    run = collect(integration)
    assert selected_reads == [members[key] / "records/selected.yaml" for key in ("second", "third")]
    aliases = [item for item in run.diagnostics if item["code"] == "FEDERATION_ROOT_ALIAS"]
    assert [(item["location"]["source"], [loc["source"] for loc in item["related_locations"]])
            for item in aliases] == [("alias", ["first"])]
    document["sources"].pop("alias")
    path.write_text(yaml.safe_dump(document))
    for root in members.values():
        shutil.rmtree(root / ".git")

    def unexpected(*args):
        pytest.fail("Policy discovery consulted Git")

    monkeypatch.setattr(federation, "prepare", unexpected)
    snapshot = inspect_policies(integration)
    assert [source.outcome for source in snapshot.federation.sources.values()] == ["complete"] * 3
    assert all(source.config.settings for source in snapshot.federation.sources.values())
    assert all(source.commit is None for source in snapshot.federation.sources.values())


def test_intrinsic_gate_and_unknown_waiver_use(roots):
    from reqspindle.engine import validate_project

    integration, members = roots
    candidate_fixture(integration, members)
    root = members["third"]
    path = root / "reqspindle.yaml"
    document = yaml.safe_load(path.read_text())
    obsolete = "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"
    derivation = "APPROVED_REQUIREMENT_FROM_UNAPPROVED"
    coverage = "REQUIREMENT_WITHOUT_TEST_COVERAGE"
    document["policies"] = {obsolete: {"severity": "off"}, derivation: {"severity": "off"},
                            coverage: {"severity": "error"}}
    document["waivers"] = [{"rule": coverage, "artifact": "FW-REQ-001", "rationale": "Fixture decision."}]
    path.write_text(yaml.safe_dump(document))

    local, _ = validate_project(root)
    source = local.federation.sources["third"]
    results = {row["rule"]: row for row in source.policy_results}
    assert results[obsolete]["summary"]["disabled"] == 2
    assert results[derivation]["unevaluated"]["intrinsic"] == 1
    assert results[coverage]["unevaluated"]["condition"] == 1
    assert source.waiver_usage[0]["usage"] == "unknown"

    complete, _ = validate_project(integration)
    source = complete.federation.sources["third"]
    assert source.waiver_usage[0]["usage"] == "used"
    assert not complete.coverage["FW-REQ-001"].mask

    wrong = members["first"] / "reqspindle.yaml"
    configuration = yaml.safe_load(wrong.read_text())
    configuration["waivers"] = document["waivers"]
    wrong.write_text(yaml.safe_dump(configuration))
    invalid, _ = validate_project(integration)
    assert invalid.federation.sources["first"].outcome == "invalid_input"
    assert any(item["code"] == "CONFIG_INVALID" and item["location"]["source"] == "first"
               for item in invalid.diagnostics)


def test_local_management_and_explicit_configuration_context(roots, project_factory):
    import json
    import subprocess
    import sys

    integration, members = roots
    candidate_fixture(integration, members)

    def cli(command, path, *args):
        return subprocess.run(
            [sys.executable, "-m", "reqspindle", command, "--project", str(path), *args],
            capture_output=True, check=False,
        )

    firmware = members["third"]
    git_directory = firmware / ".git"
    shutil.rmtree(git_directory)
    (firmware / "records/ignored.yaml").unlink()
    next_id = cli("next-id", firmware, "--type", "requirement", "--namespace", "FW", "--format", "json")
    assert next_id.returncode == 0, (next_id.stdout, next_id.stderr)
    assert b"FW-REQ-002" in next_id.stdout and not next_id.stderr
    assert cli("next-id", integration, "--type", "requirement", "--format", "json").returncode == 2
    assert cli("next-id", firmware, "--type", "requirement", "--namespace", "SYS").returncode == 2
    before = sorted(path.relative_to(integration) for path in integration.rglob("*"))
    assert cli("init", integration, "--name", "Integration", "--namespace", "INT").returncode == 2
    assert before == sorted(path.relative_to(integration) for path in integration.rglob("*"))

    standalone = project_factory(name="standalone")
    config = standalone / "reqspindle.yaml"
    authored = yaml.safe_load(config.read_text())
    authored.update(config_version="0.4", context="standalone")
    config.write_text(yaml.safe_dump(authored))
    validate = cli("validate", standalone, "--format", "json")
    assert validate.returncode == 0, (validate.stdout, validate.stderr)
    assert json.loads(validate.stdout)["report_version"] == "0.3"
    invalid = cli("validate", standalone, "--source", "minimal", "--format", "json")
    assert invalid.returncode == 2 and not invalid.stdout
    authored.pop("context")
    config.write_text(yaml.safe_dump(authored))
    invalid = cli("validate", standalone, "--format", "json")
    assert invalid.returncode == 1
    assert [row["code"] for row in json.loads(invalid.stdout)["diagnostics"]] == ["CONFIG_INVALID"]


def test_relocated_exports_and_secondary_output_confinement(roots, tmp_path):
    import json
    import subprocess
    import sys

    integration, members = roots
    candidate_fixture(integration, members)
    relocated = tmp_path / "relocated"
    relocated.mkdir()
    for path in (*members.values(), integration):
        shutil.copytree(path, relocated / path.name)
    config = relocated / integration.name / "reqspindle.yaml"
    doc = yaml.safe_load(config.read_text())
    doc["sources"] = dict(reversed(doc["sources"].items()))
    config.write_text(yaml.safe_dump(doc, sort_keys=False) + "# Different literal bytes\n")

    def cli(command, path, *args):
        return subprocess.run(
            [sys.executable, "-m", "reqspindle", command, "--project", str(path), *args],
            cwd=path.parent, capture_output=True, check=False,
        )

    for matrix in ("requirement-to-test", "requirement-to-allocation", "source-verification"):
        for fmt in ("json", "csv"):
            options = ("--matrix", matrix, "--format", fmt)
            baseline = cli("traceability", integration, *options)
            comparison = cli("traceability", config.parent, *options)
            assert baseline.returncode == comparison.returncode == 0
            assert baseline.stdout == comparison.stdout and not baseline.stderr and not comparison.stderr
    first = cli("build", integration, "--format", "json", "--output-dir", "stage")
    second = cli("build", config.parent, "--format", "json", "--output-dir", "relocated-stage")
    assert first.returncode == second.returncode == 0
    original, copied = json.loads(first.stdout), json.loads(second.stdout)
    assert original["generation"] == copied["generation"]
    replaced = cli("build", integration, "--format", "json", "--output-dir", "stage")
    assert replaced.returncode == 0
    assert json.loads(replaced.stdout)["generation"] == original["generation"]
    occupied = integration / "occupied"
    occupied.mkdir()
    sentinel = occupied / "keep.txt"
    sentinel.write_bytes(b"Unrelated")
    rejected = cli("build", integration, "--format", "json", "--output-dir", "occupied")
    assert rejected.returncode == 2 and sentinel.read_bytes() == b"Unrelated"
    assert json.loads(rejected.stdout)["diagnostics"]["portal"][0]["code"] == "OUTPUT_DESTINATION_REJECTED"
    assert original["federation_config_sha256"] != copied["federation_config_sha256"]
    out = members["second"] / "forbidden"
    protected = cli("build", integration, "--output-dir", str(out), "--format", "json")
    assert protected.returncode == 2 and not out.exists()
    assert [row["code"] for row in json.loads(protected.stdout)["diagnostics"]["portal"]] == [
        "OUTPUT_DESTINATION_REJECTED",
    ]
    alias = integration / "alias"
    alias.symlink_to(members["second"], target_is_directory=True)
    redirected = cli("build", integration, "--output-dir", str(alias / out.name), "--format", "json")
    assert redirected.returncode == 2 and not out.exists()
    assert json.loads(redirected.stdout)["diagnostics"]["portal"][0]["code"] == "OUTPUT_DESTINATION_REJECTED"


def test_member_config_and_git_observation_cannot_cross_revisions(roots, monkeypatch, selected_reads):
    """M5-IMPL-F01 and RSP-TST-248/261/281 exercise the normal build path."""
    import json
    from reqspindle.build import BuildRequest, build_project
    from reqspindle.portal.options import PortalOverrides

    integration, members = roots
    first = members["first"]
    before = git(first, "rev-parse", "HEAD")
    git(first, "checkout", "-qb", "replacement")
    config = first / "reqspindle.yaml"
    document = yaml.safe_load(config.read_text())
    document["sources"][0]["include"] = ["other/*.yaml"]
    config.write_text(yaml.safe_dump(document))
    commit(first)
    after = git(first, "rev-parse", "HEAD")
    assert before != after
    git(first, "checkout", "--detach", before)
    original = federation.load_member

    def change_revision(binding, source, budget):
        original(binding, source, budget)
        if source.key == "first":
            git(first, "checkout", "--detach", after)
            assert not git(first, "status", "--porcelain")

    monkeypatch.setattr(federation, "load_member", change_revision)
    output = bytearray()

    def write(chunk):
        output.extend(chunk)
        return len(chunk)

    request = BuildRequest(integration, PortalOverrides("review-stage", "diagnostic_allowed"), True)
    assert build_project(request, write) == 1
    result = json.loads(output)
    assert result["generation"]["mode"] == "diagnostic_only"
    assert result["validation"]["exit_code"] == 2
    assert result["publication"]["eligible"] is False
    source = result["sources"][0]
    assert (source["outcome"], source["workspace"], source["commit"]) == ("unavailable", "unknown", None)
    assert source["effective_policies"] is None
    assert selected_reads == [members[key] / "records/selected.yaml" for key in ("second", "third")]


def test_foreign_waiver_subject_rejected_by_both_commands(roots, monkeypatch):
    """M5-IMPL-F02 and RSP-TST-266/270 cover both selected contexts."""
    from reqspindle.engine import inspect_policies, validate_project

    integration, members = roots
    target = members["first"]
    path = target / "reqspindle.yaml"
    document = yaml.safe_load(path.read_text())
    document["waivers"] = [{"rule": "REQUIREMENT_WITHOUT_TEST_COVERAGE", "artifact": "THIRD-REQ-001",
                           "rationale": "Foreign subject."}]
    path.write_text(yaml.safe_dump(document))

    def assert_rejection(snapshot, source):
        item, = snapshot.diagnostics
        assert item["code"] == "CONFIG_INVALID"
        assert item["location"] == {"source": source, "path": "reqspindle.yaml"}
        assert not snapshot.operational

    def unexpected(*args, **kwargs):
        pytest.fail("Policy discovery opened Git or selected artifacts")

    with monkeypatch.context() as scoped:
        scoped.setattr(federation, "prepare", unexpected)
        scoped.setattr(federation, "member_git_binding", unexpected)
        scoped.setattr(fs, "discover", unexpected)
        assert_rejection(inspect_policies(target), None)
        assert_rejection(inspect_policies(integration), "first")
    assert_rejection(validate_project(target)[0], None)
    assert_rejection(validate_project(integration)[0], "first")
