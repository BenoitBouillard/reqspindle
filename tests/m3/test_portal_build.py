"""RSP-TST-049/050/051/052 build isolation and policy observations."""

from contextlib import contextmanager
import csv
import json
from pathlib import Path

import pytest

from reqspindle import build
from reqspindle.build_result import DestinationResult, VerifiedStage, publication_decision

PLAN = Path(__file__).resolve().parents[2] / "docs" / "planning" / "m3-implementation"


def test_publication_policy_matrix():
    with (PLAN / "fixtures" / "build-policy-matrix.tsv").open(encoding="utf-8", newline="") as data:
        rows = list(csv.DictReader(data, delimiter="\t"))
    assert len(rows) == 470
    for row in rows:
        exit_code, publication = publication_decision(
            policy=None if row["policy"] == "null" else row["policy"],
            require_clean=json.loads(row["require_clean"]),
            gate_requested=json.loads(row["gate_requested"]),
            validation={
                "exit_code": json.loads(row["validation_exit"]),
                "integrity": row["integrity"],
                "evaluation_complete": json.loads(row["evaluation_complete"]),
            },
            mode=row["generation_mode"],
            cleanliness=row["cleanliness"],
            active=json.loads(row["active_generation_verified"]),
            failed=row["disposition"] != "activated",
        )
        assert (("success", "gate_rejected", "failure")[exit_code], exit_code,
                publication["eligible"], publication["reasons"]) == (
            row["expected_status"], int(row["expected_exit"]), json.loads(row["eligible"]),
            json.loads(row["reasons"]),
        ), row["id"]


class RecordStages:
    def __init__(self):
        self.calls = []
        self.normalized = None

    @contextmanager
    def authorize(self, root, settings, engineering):
        self.calls.append("authorize")
        yield self

    def collect_resources(self, graph):
        self.calls.append("resources")
        return []

    def stage(self, normalized):
        self.calls.append("stage")
        self.normalized = normalized
        return VerifiedStage(normalized["mode"], "0" * 64, "1" * 64)

    def activate(self, stage):
        self.calls.append("activate")
        return DestinationResult("activated", True)


def output():
    buffer = bytearray()

    def write(chunk):
        buffer.extend(chunk)
        return len(chunk)

    return buffer, write


@pytest.mark.parametrize("reject", [False, True])
def test_one_evaluator_run_and_qualified_d52(project_factory, monkeypatch, reject):
    project = project_factory()
    backend = RecordStages()
    if reject:
        (project / "reqspindle.yaml").write_text(
            'config_version: "0.3"\nproject: Demo\nsources: []\nportal:\n  publication:\n'
            '    policy: diagnostic_allowed\n    require_clean: false\n',
            encoding="utf-8",
        )
    evaluation = build.evaluate_resolved

    def track(*args):
        backend.calls.append("evaluate")
        assert not reject
        return evaluation(*args)

    monkeypatch.setattr(build, "evaluate_resolved", track)
    buffer, write = output()
    code = build.build_project(build.BuildRequest(project), backend, write)
    assert code == 0, bytes(buffer)
    report = json.loads(buffer)
    if reject:
        assert backend.calls == ["authorize", "stage", "activate"]
        assert report["validation"]["status"] == "invalid"
        assert report["validation"]["integrity"] == "not_evaluated"
        assert report["provenance"]["sources"] == []
        assert backend.normalized["graph"] is None
    else:
        assert backend.calls == ["authorize", "evaluate", "resources", "stage", "activate"]
        assert report["validation"]["status"] == "success"
        assert backend.normalized["graph"] is not None
    assert report["publication"]["eligible"]
    with pytest.raises(TypeError):
        backend.normalized["evaluation"]["status"] = "altered"


def test_transport_recovery_does_not_run_stages_twice(project_factory):
    backend = RecordStages()
    buffer, write = output()
    attempts = 0

    def fail_first_write(chunk):
        nonlocal attempts
        attempts += 1
        return 0 if attempts == 1 else write(chunk)

    code = build.build_project(build.BuildRequest(project_factory()), backend, fail_first_write)
    report = json.loads(buffer)
    assert code == 2
    assert report["destination"]["active_generation_verified"]
    assert report["publication"]["reasons"] == ["BUILD_FAILURE"]
    assert [row["code"] for row in report["diagnostics"]["portal"]] == ["BUILD_RESULT_FAILED"]
    assert backend.calls == ["authorize", "resources", "stage", "activate"]


@pytest.mark.parametrize(("section", "key", "value"), [
    ("validation", "integrity", "invalid"),
    ("validation", "policy_compliance", "non_compliant"),
    ("stages", "evaluation", "completed"),
    ("stages", "configuration", "not_run"),
    ("stages", "staging", "not_run"),
    ("destination", "active_generation_verified", False),
    ("publication", "eligible", False),
])
def test_consumer_rejects_rebound_d52_facts(section, key, value):
    from reqspindle.build_result import validate_result

    payload = json.loads((PLAN / "fixtures" / "build-result-0.1.valid.json").read_bytes())
    validate_result(payload, 0)
    payload[section][key] = value
    with pytest.raises(ValueError):
        validate_result(payload, 0)


@pytest.mark.parametrize("diagnostic_only", [False, True])
def test_installed_orchestration_and_real_disk_stage(project_factory, tmp_path, diagnostic_only):
    from html.parser import HTMLParser
    from posixpath import dirname, join, normpath
    import sys

    from reqspindle.filesystem import open_directory
    from reqspindle.portal.identity import manifest_for_proof
    from reqspindle.portal.inventory import StageSink
    from reqspindle.portal.stage_verification import verify_staged_inventory
    from reqspindle.portal.stage_writer import PosixStageWriter
    from reqspindle.portal.static import render_status_pages
    from reqspindle.report import render_json

    project = project_factory()
    if diagnostic_only:
        (project / "reqspindle.yaml").write_text(
            'config_version: "0.3"\nproject: Demo\nsources: []\n', encoding="utf-8",
        )
    root = tmp_path / "stage"
    root.mkdir(mode=0o700)

    class DiskStage(RecordStages):
        def stage(self, normalized):
            def write(path, data):
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)

            with open_directory(root) as directory:
                native_stage = PosixStageWriter(directory) if sys.platform in {"linux", "darwin"} else None
                sink = StageSink(native_stage.write if native_stage else write)
                render_status_pages(normalized, sink, generator_version="0.3.0")
                proof = (root / "generation.json").read_bytes()
                manifest = render_json(manifest_for_proof(json.loads(proof), sink.entries()))
                if native_stage:
                    native_stage.seal(manifest)
                else:
                    write("manifest.json", manifest)
                inventory = verify_staged_inventory(directory, proof, sink.entries())
            return VerifiedStage(normalized["mode"], inventory.content_fingerprint, inventory.manifest_digest)

        def activate(self, stage):
            raise build.DestinationProblem("ACTIVATION_FAILED", DestinationResult("unchanged", False))

    buffer, write = output()
    outcome = build.build_project(build.BuildRequest(project), DiskStage(), write)
    assert outcome == 2, bytes(buffer)
    report = json.loads(buffer)
    assert report["stages"]["staging"] == "completed", report
    assert report["generation"]["mode"] == ("diagnostic_only" if diagnostic_only else "engineering")
    assert report["stages"]["activation"] == "failed"
    assert not report["publication"]["eligible"]

    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.targets = []

        def handle_starttag(self, tag, attributes):
            value = dict(attributes).get("href")
            if tag in {"a", "link"} and value:
                self.targets.append(value)

    for file in root.rglob("*.html"):
        parser = Links()
        parser.feed(file.read_text(encoding="utf-8"))
        relative = file.relative_to(root).as_posix()
        for target in parser.targets:
            route = target.partition("#")[0]
            if route:
                destination = normpath(join(dirname(relative), route))
                assert (root / destination).is_file(), (relative, target, destination)
    artifact_pages = list(root.glob("artifacts/*.html"))
    assert bool(artifact_pages) != diagnostic_only
    for page in artifact_pages:
        markup = page.read_text(encoding="utf-8")
        assert all(f'id="{anchor}"' in markup for anchor in (
            "overview", "authored", "relationships", "diagnostics", "provenance", "normalized",
        ))
