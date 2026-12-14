"""Approved RSP-TST-264–266 policy activation and exact-waiver assertions."""

import shutil

import yaml

from reqspindle.engine import validate_project

from test_collection import candidate_fixture, requirement, roots, write_requirements

ALLOCATION = "REQUIREMENT_WITHOUT_ALLOCATION"
COVERAGE = "REQUIREMENT_WITHOUT_TEST_COVERAGE"
DERIVATION = "APPROVED_REQUIREMENT_FROM_UNAPPROVED"
OBSOLETE = "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"


def configuration(root, policies, waivers=()):
    path = root / "reqspindle.yaml"
    data = yaml.safe_load(path.read_text())
    data["policies"] = {rule: {"severity": level} for rule, level in policies.items()}
    data["waivers"] = list(waivers)
    path.write_text(yaml.safe_dump(data))


def results(project, source="third"):
    snapshot, cleanup = validate_project(project)
    assert not cleanup
    rows = snapshot.federation.sources[source].policy_results
    return snapshot, {row["rule"]: row for row in rows}


def test_tst_264_intrinsic_and_context_precedence(roots):
    integration, members = roots
    candidate_fixture(integration, members)
    root = members["third"]
    relation = {"type": "derives_from", "target": "SYS-REQ-001"}
    req = requirement("FW-REQ-001", relationships=[relation])
    configuration(root, {DERIVATION: "off", OBSOLETE: "off"})
    write_requirements(root, [req])
    report, rows = results(root)
    assert rows[DERIVATION]["unevaluated"]["intrinsic"] == 1
    assert rows[OBSOLETE]["summary"]["disabled"] == 1
    assert rows[ALLOCATION]["unevaluated"]["context"] == 1
    assert not report.errors

    write_requirements(root, [{**req, "status": "draft"}])
    _, rows = results(root)
    assert rows[DERIVATION]["summary"]["not_applicable"] == 1
    assert rows[DERIVATION]["summary"]["disabled"] == 0

    write_requirements(root, [req])
    configuration(root, {OBSOLETE: "error", ALLOCATION: "error"})
    report, rows = results(root)
    assert rows[OBSOLETE]["unevaluated"]["condition"] == 1
    assert rows[ALLOCATION]["summary"]["violated"] == 1
    assert {row["code"] for row in report.diagnostics if row["severity"] == "error"} == {ALLOCATION}

    external = {"type": "allocated_to", "target": "SRV-CMP-001"}
    write_requirements(root, [{**req, "relationships": [relation, external]}])
    report, rows = results(root)
    assert rows[ALLOCATION]["unevaluated"]["condition"] == 1
    assert not report.errors
    _, rows = results(integration)
    assert rows[ALLOCATION]["summary"]["passed"] == 1
    assert rows[OBSOLETE]["summary"]["passed"] == 2

    component = {"id": "FW-CMP-001", "type": "component", "title": "Local component",
                 "status": "approved", "description": "Witness."}
    local = {"type": "allocated_to", "target": component["id"]}
    write_requirements(root, [component, {**req, "relationships": [relation, local]}])
    _, rows = results(root)
    assert rows[ALLOCATION]["summary"]["passed"] == 1


def test_tst_265_policy_settings_and_tst_266_waiver_use(roots):
    integration, members = roots
    candidate_fixture(integration, members)
    system, server = members["first"], members["second"]
    waiver = {"rule": COVERAGE, "artifact": "SYS-REQ-002", "rationale": "Approved fixture exception."}
    configuration(system, {COVERAGE: "error"}, [waiver])
    configuration(server, {COVERAGE: "off"})
    report, rows = results(integration, "first")
    assert rows[COVERAGE]["summary"]["passed"] == rows[COVERAGE]["summary"]["waived"] == 1
    assert report.coverage["SYS-REQ-001"].mask and not report.coverage["SYS-REQ-002"].mask
    assert report.federation.sources["first"].waiver_usage[0]["usage"] == "used"
    assert report.federation.sources["second"].policy_results is not None

    artifact = server / "records/selected.yaml"
    server_records = yaml.safe_load(artifact.read_text())["artifacts"]
    test = next(row for row in server_records if row["id"] == "SRV-TST-001")
    test["relationships"] = [{"type": "verifies", "target": "SRV-REQ-001"}]
    write_requirements(server, server_records)
    report, rows = results(integration, "first")
    assert rows[COVERAGE]["summary"]["violated"] == rows[COVERAGE]["summary"]["waived"] == 1
    violations = [row for row in report.diagnostics if row["code"] == COVERAGE
                  and row["outcome"] == "violated" and row["severity"] == "error"]
    assert [(row["artifact_id"], row["location"]["source"]) for row in violations] == [("SYS-REQ-001", "first")]

    local, rows = results(system, "first")
    assert rows[COVERAGE]["unevaluated"]["condition"] == 2
    assert local.federation.sources["first"].waiver_usage[0]["usage"] == "unknown"
    assert all(row["code"] != "WAIVER_UNUSED" for row in local.diagnostics)
    configuration(system, {COVERAGE: "off"}, [waiver])
    local, rows = results(system, "first")
    assert rows[COVERAGE]["summary"]["disabled"] == 2
    assert local.federation.sources["first"].waiver_usage[0]["unused_reason"] == "rule_disabled"

    configuration(system, {COVERAGE: "error"}, [waiver])
    shutil.rmtree(server)
    incomplete, _ = validate_project(integration)
    source = incomplete.federation.sources["first"]
    assert source.policy_results is None and source.waiver_usage is None
    assert all(row["code"] != "WAIVER_UNUSED" for row in incomplete.diagnostics)


def test_source_presentation_fixture(roots):
    """Build the RSP-TST-273 Chrome fixture from the installed package."""
    import json
    import subprocess
    import sys

    integration, members = roots
    candidate_fixture(integration, members)
    configuration(members["first"], {COVERAGE: "error"}, [
        {"rule": COVERAGE, "artifact": "SYS-REQ-002", "rationale": "Source presentation fixture."},
    ])
    configuration(members["second"], {COVERAGE: "off"})
    build = subprocess.run(
        [sys.executable, "-m", "reqspindle", "build", "--project", str(integration),
         "--output-dir", "closure-portal", "--format", "json"], capture_output=True, check=False,
    )
    assert build.returncode == 0 and not build.stderr, build
    assert json.loads(build.stdout)["generation"]["mode"] == "engineering"
