"""Installed CLI checks for RSP-TST-001, 009, 010, 013, 016 and 017."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sysconfig

import pytest

from conftest import ROOT, cli, codes, git, payload


@pytest.mark.parametrize(("scenario", "exit_code"), [("success", 0), ("invalid", 1), ("failure", 2)])
def test_normative_installed_reports(project_factory, scenario, exit_code):
    project = project_factory(committed=exit_code != 2)
    if exit_code == 1:
        shutil.copyfile(project / "artifacts/health-check.md", project / "artifacts/health-check-copy.md")
    data = payload(cli(project), exit_code)
    expected = json.loads((ROOT / "examples/reports" / f"{scenario}.json").read_bytes())
    if exit_code != 2:
        expected["sources"][0]["commit"] = git(project, "rev-parse", "HEAD")
    assert data == expected


def test_defaults_and_usage(project_factory):
    project = project_factory()
    scripts = Path(sysconfig.get_path("scripts"))
    command = [str(scripts / ("reqspindle.exe" if os.name == "nt" else "reqspindle"))]
    text = subprocess.run(command + ["validate"], cwd=project, capture_output=True)
    assert text.returncode == 0 and text.stdout.startswith(b"Success")
    assert not text.stderr
    explicit = cli(project, json_mode=False)
    assert explicit.stdout == text.stdout
    for args in (["--format", "xml"], ["--project"], ["--format", "json", "--format", "json"]):
        usage = subprocess.run(command + ["validate"] + args, cwd=project, capture_output=True)
        assert usage.returncode == 2 and not usage.stdout and b"usage:" in usage.stderr
    help_result = subprocess.run(command + ["validate", "--help"], cwd=project, capture_output=True)
    assert help_result.returncode == 0 and b"--project" in help_result.stdout


def test_deterministic_reports(project_factory, tmp_path):
    project = project_factory()
    other = tmp_path / "second"
    shutil.copytree(project, other)

    def compare_reports(label, **runs):
        outcomes = {(result.returncode, result.stdout, result.stderr) for result in runs.values()}
        if len(outcomes) != 1:
            details = []
            for name, result in runs.items():
                stem = tmp_path / f"{label}-{name}"
                stem.with_suffix(".stdout").write_bytes(result.stdout)
                stem.with_suffix(".stderr").write_bytes(result.stderr)
                details.append(f"{name} exited {result.returncode}\n"
                               f"stdout: {result.stdout!r}\nstderr: {result.stderr!r}")
            pytest.fail(f"{label} reports differ, saved to {tmp_path}\n" + "\n".join(details))

    clean = cli(project)
    compare_reports("clean", original=clean, repeat=cli(project), copy=cli(other))
    payload(clean, 0)
    for folder, sequence in ((project, ["c", "a", "b"]), (other, ["b", "c", "a"])):
        for name in sequence:
            (folder / f"artifacts/{name}.yaml").write_bytes(b"bad: [")
    failed = cli(project)
    compare_reports("invalid", original=failed, copy=cli(other))
    assert str(project).encode() not in failed.stdout
    assert codes(payload(failed, 1)) == ["YAML_INVALID"] * 3


def test_all_types_have_no_future_policy(project_factory):
    project = project_factory("all-types")
    result = payload(cli(project), 0)
    records = [item["record"] for item in result["graph"]["artifacts"]]
    assert len(records) == 11 and len({record["type"] for record in records}) == 10
    assert sum(len(record.get("relationships", [])) for record in records) == 12
    file = project / "artifacts/catalogue.yaml"
    text = file.read_text().replace(
        "      - {type: addresses, target: ALL-UC-001}",
        "      - {type: addresses, target: ALL-UC-001}\n"
        "      - {type: derives_from, target: ALL-REQ-002}",
    )
    file.write_text(text, encoding="utf-8")
    assert payload(cli(project), 0)["summary"]["artifacts"] == 11


@pytest.mark.parametrize(("kind", "code", "exit_code"), [
    ("missing", "CONFIG_MISSING", 1), ("malformed", "YAML_INVALID", 1),
    ("version", "CONFIG_VERSION_UNSUPPORTED", 1), ("foreign", "CONFIG_INVALID", 1),
    ("invalid", "CONFIG_INVALID", 1), ("git", "GIT_UNAVAILABLE", 2),
    ("root", "GIT_ROOT_INVALID", 2), ("api", "SOURCE_COUNT_UNSUPPORTED", 1),
])
def test_config_and_git_failure_codes(project_factory, kind, code, exit_code):
    project = project_factory(initialize=kind != "root")
    config = project / "reqspindle.yaml"
    env = None
    if kind == "missing":
        config.unlink()
    elif kind == "malformed":
        config.write_bytes(b"bad: [")
    elif kind == "version":
        config.write_bytes(b'config_version: "7.0"\n')
    elif kind == "foreign":
        config.write_text(config.read_text().replace("path: .", "path: .."), encoding="utf-8")
    elif kind == "invalid":
        config.write_bytes(b'config_version: "0.1"\nunknown: true\n')
    elif kind == "git":
        env = {**os.environ, "PATH": ""}
    elif kind == "api":
        shutil.copyfile(ROOT / "examples/apiscale/reqspindle.yaml", config)
    data = payload(cli(project, env=env), exit_code)
    assert codes(data) == [code]
    assert data["sources"] == []


def test_evidence_and_remote_are_inert(project_factory):
    import socket

    project = project_factory("all-types")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.setblocking(False)
        endpoint = f"http://127.0.0.1:{listener.getsockname()[1]}"
        artifact = project / "artifacts/catalogue.yaml"
        artifact.write_text(artifact.read_text().replace(
            "https://example.invalid/synthetic-readiness-evidence", endpoint + "/evidence",
        ), encoding="utf-8")
        git(project, "config", "remote.origin.url", endpoint + "/repository")
        assert payload(cli(project), 0)["summary"]["artifacts"] == 11
        with pytest.raises(BlockingIOError):
            listener.accept()
