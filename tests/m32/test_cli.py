"""I2 checks for RSP-TST-200, RSP-TST-204 and RSP-TST-213."""

from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import subprocess
import sysconfig

import pytest

from conftest import cli
from reqspindle.schema import VERSIONED_SCHEMAS, validator


def installed(folder, *args, env=None):
    executable = Path(sysconfig.get_path("scripts")) / ("reqspindle.exe" if os.name == "nt" else "reqspindle")
    return subprocess.run([executable, *args], cwd=folder, env=env, capture_output=True, check=False)


def test_installed_project_independent_commands(project_factory):
    project = project_factory(initialize=False)
    env = {**os.environ, "PATH": ""}
    result = installed(project, "--version", env=env)
    assert (result.returncode, result.stdout, result.stderr) == (
        0, (version("reqspindle") + "\n").encode(), b"",
    )
    help_result = installed(project, "--help", env=env)
    assert help_result.returncode == 0 and b"--version" in help_result.stdout
    assert help_result.stderr == b""
    for name in ("rules", "policies"):
        result = installed(project, name, "--format", "json", env=env)
        assert result.returncode == 0 and result.stderr == b""
        report = json.loads(result.stdout)
        validator(VERSIONED_SCHEMAS[name, "0.3" if name == "rules" else "0.2"]).validate(report)
        assert len(report["rules" if name == "rules" else "effective_policies"]) == (
            48 if name == "rules" else 16
        )


@pytest.mark.parametrize("args", [
    (), ("--unknown",), ("--version", "--version"), ("--version", "validate"),
    ("--version", "--unknown"), ("validate", "--format"), ("validate", "--project"),
    ("validate", "--project", ".", "--project", "."), ("validate", "--verb"),
    ("validate", "--verbose", "--verbose"), ("validate", "--verbose", "--format", "json"),
    ("validate", "--format", "text", "--format", "json"), ("rules", "--project", "."),
    ("policies", "--verbose"), ("build", "--require-clean", "--allow-dirty"),
])
def test_bad_invocation_stays_on_stderr(tmp_path, args):
    result = installed(tmp_path, *args, env={**os.environ, "PATH": ""})
    assert result.returncode == 2 and result.stdout == b"" and b"usage:" in result.stderr


def test_unborn_build_retains_head_gate(project_factory, tmp_path):
    project = project_factory(committed=False)
    destination = tmp_path / "output"
    result = installed(project, "build", "--project", str(project), "--output-dir",
                       str(destination), "--format", "json")
    assert result.returncode == 2 and result.stderr == b""
    report = json.loads(result.stdout)
    assert report["build_version"] == "0.2"
    assert report["validation"]["status"] == "failure"
    assert b"GIT_HEAD_UNRESOLVED" in result.stdout
    assert not destination.exists()


DIAGNOSTIC = re.compile(r"^(?:(\S+): )?([A-Z_]+) \((error|warning|info)(, waived)?\): (.*)$")


def compare_views(project, status):
    process = cli(project)
    assert process.returncode == status and process.stderr == b""
    report = json.loads(process.stdout)
    validator(VERSIONED_SCHEMAS["report", "0.3"]).validate(report)
    for verbose in (False, True):
        args = ["--format", "text", "--verbose"] if verbose else []
        process = cli(project, *args, json_mode=False)
        assert process.returncode == status and process.stderr == b""
        lines = process.stdout.decode().splitlines()
        assert lines[0].lower() == report["status"]
        assert f'Integrity {report["integrity"]}, compliance {report["policy_compliance"]}.' in lines
        assert ", ".join(f"{count} {key}" for key, count in sorted(report["summary"].items())) in [
            ", ".join(sorted(line.split(", "), key=lambda item: item.split(" ", 1)[-1]))
            for line in lines
        ]
        evaluation = "complete" if report["evaluation_complete"] else "incomplete"
        diagnostics = "complete" if report["diagnostics_complete"] else "incomplete"
        counts = report["diagnostic_counts"]
        assert (f"Evaluation {evaluation}. Diagnostics {diagnostics}: "
                f'{counts["detected"]} detected, {counts["exported"]} exported, '
                f'{counts["omitted"]} omitted.') in lines
        expected = []
        for item in report["diagnostics"]:
            loc = item["location"] or {}
            place = "/".join(loc[field] for field in ("source", "path") if loc.get(field))
            expected.append((place or None, item["code"], item["severity"],
                             ", waived" if item.get("outcome") == "waived" else None,
                             item["message"]))
        actual = [match.groups() for line in lines if (match := DIAGNOSTIC.fullmatch(line))]
        assert actual == expected
        for row in report["effective_policies"] or []:
            assert any(line.startswith(row["rule"] + ": ") for line in lines) == verbose
        for row in report["policy_results"] or []:
            assert any(line.startswith(f'{row["rule"]} ({row["unit"]}):') for line in lines) == verbose
    return report


def test_same_validation_facts_for_warning_error_and_waiver(project_factory):
    project = project_factory()
    (project / "artifacts/actor.yaml").write_text(
        'schema_version: "0.1"\nartifacts: [{id: DEMO-ACT-001, type: actor,'
        ' title: Operator, status: in_review, description: Service operator}]\n', encoding="utf-8",
    )
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text(encoding="utf-8").replace('"0.1"', '"0.2"'), encoding="utf-8")
    warning = compare_views(project, 0)
    [actor] = [row for row in warning["diagnostics"] if row["code"] == "ACTOR_UNUSED"]
    assert actor["severity"] == "warning" and actor["message"].startswith("An actor needs ")
    with config.open("a", encoding="utf-8") as file:
        file.write("policies:\n  ACTOR_UNUSED: {severity: error}\n")
    blocked = compare_views(project, 1)
    [actor] = [row for row in blocked["diagnostics"] if row["code"] == "ACTOR_UNUSED"]
    assert actor["severity"] == "error" and actor["outcome"] == "violated"
    with config.open("a", encoding="utf-8") as file:
        file.write("waivers:\n  - {rule: ACTOR_UNUSED, artifact: DEMO-ACT-001, rationale: Fixture}\n")
    waived = compare_views(project, 0)
    [actor] = [row for row in waived["diagnostics"] if row["code"] == "ACTOR_UNUSED"]
    assert actor["severity"] == "error" and actor["outcome"] == "waived"


@pytest.mark.parametrize("count", (1, 1001))
def test_selected_findings_and_clipping(project_factory, count):
    project = project_factory()
    (project / "artifacts/bad.yaml").write_text(
        'schema_version: "0.1"\nartifacts:\n' + "  - []\n" * count, encoding="utf-8",
    )
    report = compare_views(project, 1)
    assert report["diagnostic_counts"] == {
        "detected": count, "exported": min(count, 1000), "omitted": max(count - 1000, 0),
    }


def test_operational_failure_has_same_text_and_json_facts(project_factory):
    report = compare_views(project_factory(committed=False), 2)
    assert report["diagnostics"][0]["code"] == "GIT_HEAD_UNRESOLVED"
    assert not report["evaluation_complete"]
