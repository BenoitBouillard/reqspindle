"""I1 procedures for RSP-TST-203 and the empty-input portion of RSP-TST-213."""

from copy import deepcopy
from importlib.resources import files
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig

import pytest

from conftest import ROOT, cli, codes, commit, git
from reqspindle.schema import VERSIONED_SCHEMAS, validator

EMPTY = b'schema_version: "0.1"\nartifacts: []\n'
EMPTY_GRAPH = {"artifacts": [], "incoming": {}}


def validate(project, exit_code, executable=None):
    if executable is None:
        process = cli(project)
    else:
        process = subprocess.run(
            [executable, "validate", "--project", str(project), "--format", "json"],
            cwd=project.parent, capture_output=True, check=False,
        )
    assert (process.returncode, process.stderr) == (exit_code, b""), process.stdout
    report = json.loads(process.stdout)
    validator(VERSIONED_SCHEMAS["report", report["report_version"]]).validate(report)
    return report


def assert_empty(report, files):
    assert report["report_version"] == "0.3"
    assert report["integrity"] == "valid"
    assert report["graph"] == EMPTY_GRAPH
    assert report["summary"]["files"] == files
    assert report["summary"]["artifacts"] == 0
    assert len(report["policy_results"]) == 16


def test_discovery_successor(project_factory):
    project = project_factory()
    with (project / "reqspindle.yaml").open("a", encoding="utf-8") as file:
        file.write("      - artifacts/health-check.md\n      - artifacts/nomatch*.yaml\n")
    (project / "outside.yaml").write_bytes(b"not valid: [")
    (project / ".gitignore").write_bytes(b"ignored.yaml\n")
    (project / "artifacts/ignored.yaml").write_bytes(b"not valid: [")
    (project / "artifacts/UPPER.YAML").write_bytes(b"not valid: [")
    # git mv records the case-only rename on case-insensitive file systems too (core.ignorecase).
    git(project, "mv", "artifacts/use-cases.yaml", "artifacts/Use-Cases.yaml")
    commit(project)
    report = validate(project, 0)
    assert report["summary"]["files"] == report["summary"]["artifacts"] == 2
    assert report["diagnostics"] == []
    assert report["sources"] == [{
        "key": "minimal", "commit": git(project, "rev-parse", "HEAD"), "workspace": "clean",
    }]
    assert [(row["record"]["id"], row["location"]) for row in report["graph"]["artifacts"]] == [
        ("DEMO-REQ-001", {"source": "minimal", "path": "artifacts/health-check.md"}),
        ("DEMO-UC-001", {"source": "minimal", "path": "artifacts/Use-Cases.yaml"}),
    ]

    (project / "artifacts/health-check.md").unlink()
    (project / "artifacts/Use-Cases.yaml").unlink()
    report = validate(project, 0)
    assert_empty(report, 0)
    assert report["diagnostics"] == []
    assert report["sources"] == [{
        "key": "minimal", "commit": git(project, "rev-parse", "HEAD"), "workspace": "dirty",
    }]
    commit(project)
    report = validate(project, 0)
    assert_empty(report, 0)
    assert report["diagnostics"] == []
    assert report["sources"] == [{
        "key": "minimal", "commit": git(project, "rev-parse", "HEAD"), "workspace": "clean",
    }]



@pytest.fixture
def empty_project(project_factory):
    project = project_factory()
    shutil.rmtree(project / "artifacts")
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text(encoding="utf-8").replace('"0.1"', '"0.2"')
                      .replace("[DEMO]", "[DENSE]"), encoding="utf-8")
    commit(project)
    return project


def test_empty_graph_and_waiver_hygiene(empty_project):
    project = empty_project
    directory = project / "artifacts"
    for files in (0, 9):
        if files:
            directory.mkdir()
            for index in range(files):
                (directory / f"empty-{index}.yaml").write_bytes(EMPTY)
            commit(project)
        report = validate(project, 0)
        assert_empty(report, files)
        assert report["sources"][0]["workspace"] == "clean"
        assert report["policy_compliance"] == "compliant"
        assert report["diagnostics"] == []
        assert all(not any(row["summary"].values()) for row in report["policy_results"])

    config = project / "reqspindle.yaml"
    with config.open("a", encoding="utf-8") as file:
        file.write("waivers:\n  - {rule: ACTOR_UNUSED, artifact: DENSE-ACT-001, rationale: Fixture}\n")
    warning = validate(project, 0)
    assert_empty(warning, 9)
    assert codes(warning) == ["WAIVER_UNUSED"]
    assert warning["diagnostics"][0]["reason"] == "artifact_missing"
    assert warning["summary"]["warnings"] == 1
    assert warning["summary"]["waived"] == 0
    with config.open("a", encoding="utf-8") as file:
        file.write("policies:\n  WAIVER_UNUSED: {severity: error}\n")
    error = validate(project, 1)
    assert_empty(error, 9)
    assert error["policy_compliance"] == "non_compliant"
    assert codes(error) == ["WAIVER_UNUSED"]
    assert error["summary"]["errors"] == 1
    assert error["summary"]["waived"] == 0

    shutil.rmtree(directory)
    directory.mkdir()
    (directory / "one.yaml").write_bytes(
        b'schema_version: "0.1"\nartifacts: [{id: DENSE-ACT-001, type: actor,'
        b' title: Actor, status: draft, description: One actor}]\n'
    )
    config.write_text(config.read_text(encoding="utf-8").split("waivers:")[0], encoding="utf-8")
    result = validate(project, 0)
    assert result["summary"]["files"] == result["summary"]["artifacts"] == 1
    [actor] = result["graph"]["artifacts"]
    assert actor["record"]["id"] == "DENSE-ACT-001"


@pytest.mark.parametrize(("filename", "content", "code"), [
    ("bad.yaml", b"artifacts: [", "YAML_INVALID"),
    ("bad.yaml", b'schema_version: "0.1"\n', "ARTIFACT_SCHEMA_INVALID"),
    ("bad.yaml", EMPTY.replace(b"[]", b"no"), "ARTIFACT_SCHEMA_INVALID"),
    ("bad.md", b"---\n" + EMPTY + b"---\n", "MARKDOWN_INVALID"),
    ("bad.md", b"---\n" + EMPTY.replace(b"[]", b"[{}, {}]") + b"---\n", "MARKDOWN_INVALID"),
])
def test_bad_input_is_not_empty(empty_project, filename, content, code):
    directory = empty_project / "artifacts"
    directory.mkdir()
    (directory / filename).write_bytes(content)
    report = validate(empty_project, 1)
    assert report["graph"] is None
    assert codes(report) == [code]


def test_unborn_head_is_not_empty(project_factory):
    project = project_factory(committed=False)
    shutil.rmtree(project / "artifacts")
    report = validate(project, 2)
    assert report["graph"] is None
    assert codes(report) == ["GIT_HEAD_UNRESOLVED"]


def test_installed_v031_compatibility(empty_project, project_factory):
    baseline_python = os.environ.get("RSP_BASELINE_PYTHON")
    if baseline_python is None:
        pytest.skip("Set RSP_BASELINE_PYTHON to the installed v0.3.1 reference interpreter")
    baseline = str(Path(baseline_python).with_name("reqspindle" + (".exe" if sys.platform == "win32" else "")))
    candidate = str(Path(sysconfig.get_path("scripts")) / Path(baseline).name)
    assert subprocess.check_output(
        [baseline_python, "-c", 'from importlib.metadata import version; print(version("reqspindle"))']
    ) == b"0.3.1\n"

    def catalogue(executable):
        process = subprocess.run([executable, "rules", "--format", "json"],
                                 cwd=empty_project.parent, capture_output=True, check=True)
        assert process.stderr == b""
        data = json.loads(process.stdout)
        validator(VERSIONED_SCHEMAS["rules", data["rules_version"]]).validate(data)
        return {row["code"]: row for row in data["rules"]}

    old, new = catalogue(baseline), catalogue(candidate)
    from reqspindle.report import FEDERATION_MESSAGES

    assert set(FEDERATION_MESSAGES) <= new.keys()
    new = {code: row for code, row in new.items() if code not in FEDERATION_MESSAGES}
    assert len(old) == 43 and len(new) == 44
    assert new.pop("REQUIREMENT_WITHOUT_TEST_COVERAGE")["unit"] == "artifact"
    for field in ("description", "intrinsic_applicability"):
        assert old["NO_ARTIFACTS"][field] != new["NO_ARTIFACTS"].pop(field)
        old["NO_ARTIFACTS"].pop(field)
    for code in ("ACTOR_UNUSED", "INTERFACE_WITHOUT_COMPONENT", "INTERFACE_WITHOUT_REQUIREMENT"):
        assert old[code]["description"].startswith("A ")
        old[code]["description"] = "An " + old[code]["description"][2:]
    assert new == old
    pinned = {}
    for kind, version, path in (
        ("report", "0.2", ("$defs", "graph", "properties", "artifacts")),
        ("artifacts", "0.1", ("properties", "artifacts")),
    ):
        filename = f"{kind}-{version}.schema.json"
        installed_baseline = subprocess.check_output([
            baseline_python, "-c",
            "from importlib.resources import files; import sys; "
            "sys.stdout.buffer.write(files('reqspindle').joinpath('schemas', sys.argv[1]).read_bytes())",
            filename,
        ])
        pinned[kind] = json.loads(installed_baseline)
        expected = deepcopy(pinned[kind])
        constraint = expected
        for key in path:
            constraint = constraint[key]
        assert constraint.pop("minItems") == 1
        source = (ROOT / "schemas" / filename).read_bytes()
        assert source == files("reqspindle").joinpath("schemas", filename).read_bytes()
        assert expected == VERSIONED_SCHEMAS[kind, version]

    legacy_report = validator(pinned["report"])
    nonempty = project_factory(name="nonempty")
    for executable in (baseline, candidate):
        report = validate(nonempty, 0, executable)
        assert len(report["graph"]["artifacts"]) == 2
        if executable == baseline:
            legacy_report.validate(report)
        else:
            assert not legacy_report.is_valid(report)

    unavailable = validate(empty_project, 1, baseline)
    assert unavailable["graph"] is None
    assert codes(unavailable) == ["NO_ARTIFACTS"]
    legacy_report.validate(unavailable)

    directory = empty_project / "artifacts"
    for count in (0, 9):
        if count:
            directory.mkdir()
            for index in range(count):
                (directory / f"empty-{index}.yaml").write_bytes(EMPTY)
            commit(empty_project)
        report = validate(empty_project, 0)
        assert_empty(report, count)
        assert report["diagnostics"] == []
        assert not legacy_report.is_valid(report)
        # Reconstruct the historical 0.2 representation to isolate the 0.3.1
        # empty-graph cardinality assertion from the M4 envelope transition.
        historical = {key: value for key, value in report.items()
                      if key not in {"coverage", "coverage_policy"}}
        historical["report_version"] = "0.2"
        for field in ("policy_results", "effective_policies"):
            historical[field] = [row for row in historical[field]
                                 if row["rule"] != "REQUIREMENT_WITHOUT_TEST_COVERAGE"]
        validator(VERSIONED_SCHEMAS["report", "0.2"]).validate(historical)
        [graph_error] = legacy_report.iter_errors(historical)
        assert list(graph_error.path) == ["graph"]
        [minimum_error] = [error for error in graph_error.context if error.validator == "minItems"]
        assert list(minimum_error.absolute_path) == ["graph", "artifacts"]
        assert minimum_error.validator_value == 1

    assert codes(validate(empty_project, 1, baseline)) == ["ARTIFACT_SCHEMA_INVALID"] * 9
    (directory / "empty.md").write_bytes(b"---\n" + EMPTY + b"---\n")
    for report in (validate(empty_project, 1), validate(empty_project, 1, baseline)):
        assert report["graph"] is None and "MARKDOWN_INVALID" in codes(report)
        if report["report_version"] == "0.2":
            legacy_report.validate(report)
        else:
            assert not legacy_report.is_valid(report)
