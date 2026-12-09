"""Local pipeline checks for RSP-TST-002, 005, 007, 008, 011, 015, 017 and 018."""

import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest

from conftest import cli, codes, commit, git, payload
from reqspindle import engine, filesystem
from reqspindle.report import Problem


def test_discovery_eligibility_and_unique_paths(project_factory):
    project = project_factory()
    config = project / "reqspindle.yaml"
    with config.open("a", encoding="utf-8") as file:
        file.write("      - artifacts/health-check.md\n      - artifacts/nomatch*.yaml\n")
    (project / "outside.yaml").write_bytes(b"not valid: [")
    (project / ".gitignore").write_bytes(b"ignored.yaml\n")
    (project / "artifacts/ignored.yaml").write_bytes(b"not valid: [")
    (project / "artifacts/UPPER.YAML").write_bytes(b"not valid: [")
    report = payload(cli(project), 0)
    assert report["summary"]["files"] == 2
    assert [row["location"]["path"] for row in report["graph"]["artifacts"]] == [
        "artifacts/health-check.md", "artifacts/use-cases.yaml",
    ]
    shutil.rmtree(project / "artifacts")
    assert codes(payload(cli(project), 1)) == ["NO_ARTIFACTS"]


def test_duplicates_aggregate_invalid_sibling(project_factory):
    project = project_factory()
    record = (project / "artifacts/health-check.md").read_text()
    (project / "artifacts/duplicate.md").write_text(record, encoding="utf-8")
    (project / "artifacts/third.md").write_text(
        "\n".join(line for line in record.splitlines() if not line.startswith("    title:")),
        encoding="utf-8",
    )
    data = payload(cli(project), 1)
    duplicate = [item for item in data["diagnostics"] if item["code"] == "DUPLICATE_ID"]
    assert len(duplicate) == 1
    assert duplicate[0]["location"]["path"] == "artifacts/duplicate.md"
    assert [loc["path"] for loc in duplicate[0]["related_locations"]] == [
        "artifacts/health-check.md", "artifacts/third.md",
    ]


def test_reverse_lookup_fan_in_with_isolated_artifact(project_factory):
    project = project_factory()
    record = (project / "artifacts/health-check.md").read_text()
    (project / "artifacts/second.md").write_text(record.replace("REQ-001", "REQ-002"), encoding="utf-8")
    (project / "artifacts/actor.yaml").write_text(
        'schema_version: "0.1"\nartifacts: [{id: DEMO-ACT-001, type: actor, title: Actor, '
        'status: draft, description: Standalone}]\n', encoding="utf-8",
    )
    graph = payload(cli(project), 0)["graph"]
    assert graph["incoming"]["DEMO-ACT-001"] == []
    assert graph["incoming"]["DEMO-UC-001"] == [
        {"source": "DEMO-REQ-001", "edge_index": 0}, {"source": "DEMO-REQ-002", "edge_index": 0},
    ]
    index = {x["record"]["id"]: x["record"] for x in graph["artifacts"]}
    for edge in graph["incoming"]["DEMO-UC-001"]:
        assert index[edge["source"]]["relationships"][edge["edge_index"]] == {
            "type": "addresses", "target": "DEMO-UC-001",
        }


def test_dirty_and_detached_head(project_factory):
    project = project_factory()
    (project / ".gitignore").write_bytes(b"ignored\n")
    commit(project)
    git(project, "checkout", "--detach", "-q")
    commit_id = git(project, "rev-parse", "HEAD")

    def state():
        item = payload(cli(project), 0)["sources"][0]
        assert item["commit"] == commit_id and item["key"] == "minimal"
        return item["workspace"]

    (project / "ignored").touch()
    assert state() == "clean"
    (project / "untracked").touch()
    assert state() == "dirty"
    (project / "untracked").unlink()
    with (project / "artifacts/health-check.md").open("a", encoding="utf-8") as file:
        file.write("Edited body\n")
    assert state() == "dirty"
    git(project, "add", "artifacts/health-check.md")
    assert state() == "dirty"


@pytest.mark.parametrize("include", ["/tmp/*.yaml", "../*.md", "C:/artifact.yaml", "a\\\\b", "NUL.yaml",
                                     "artifacts/**/*.yaml", "artifacts/a?.yaml"])
def test_unsafe_includes(project_factory, include):
    project = project_factory()
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text() + f"      - {json.dumps(include)}\n", encoding="utf-8")
    assert codes(payload(cli(project), 1)) == ["CONFIG_INVALID"]


@pytest.mark.parametrize("where", ["file", "dir", "config"])
def test_refuse_symlinks(project_factory, tmp_path, where):
    project = project_factory()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "test.yaml").write_text("outside canary")
    try:
        if where == "file":
            (project / "artifacts/link.yaml").symlink_to(outside / "test.yaml")
        elif where == "dir":
            shutil.rmtree(project / "artifacts")
            (project / "artifacts").symlink_to(outside, target_is_directory=True)
        else:
            (project / "reqspindle.yaml").unlink()
            (project / "reqspindle.yaml").symlink_to(outside / "test.yaml")
    except OSError as exc:
        pytest.skip(f"Platform cannot create fixture symlink: {exc}")
    process = cli(project)
    assert codes(payload(process, 1)) == ["PATH_UNSAFE"]
    assert b"outside canary" not in process.stdout and str(outside).encode() not in process.stdout


@pytest.mark.skipif(os.name != "nt", reason="Junction fixture requires Windows")
def test_windows_junction(project_factory, tmp_path):
    project = project_factory()
    external = tmp_path / "junction-target"
    external.mkdir()
    shutil.rmtree(project / "artifacts")
    created = subprocess.run(["cmd", "/c", "mklink", "/J", str(project / "artifacts"), str(external)],
                             capture_output=True)
    if created.returncode:
        pytest.skip("Runner cannot create a junction")
    assert codes(payload(cli(project), 1)) == ["PATH_UNSAFE"]


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="FIFO fixture requires POSIX")
def test_fifo_is_never_opened(project_factory):
    project = project_factory()
    os.mkfifo(project / "artifacts/channel.yaml")
    assert codes(payload(cli(project), 1)) == ["PATH_UNSAFE"]


def test_nested_git_root_is_rejected(project_factory):
    project = project_factory()
    git(project / "artifacts", "init", "-q")
    assert codes(payload(cli(project), 1)) == ["PATH_UNSAFE"]


def test_safe_git_configuration_and_readonly_snapshot(project_factory, tmp_path):
    project = project_factory()
    marker = tmp_path / "executed"
    script = project / "helper.sh"
    script.write_text(f"#!/bin/sh\ntouch '{marker.as_posix()}'\n", encoding="utf-8")
    script.chmod(0o755)
    (project / ".gitattributes").write_bytes(b"*.yaml filter=canary\n")
    commit(project)
    git(project, "config", "filter.canary.clean", f"sh {script.as_posix()}")
    git(project, "config", "core.fsmonitor", f"sh {script.as_posix()}")
    git(project, "config", "include.path", str(tmp_path / "missing-config"))
    before = {p.relative_to(project): p.read_bytes() for p in project.rglob("*") if p.is_file()}
    result = payload(cli(project, env={**os.environ, "GIT_DIR": str(tmp_path / "fake")}), 0)
    assert result["sources"][0]["workspace"] == "clean"
    assert not marker.exists()
    assert before == {p.relative_to(project): p.read_bytes() for p in project.rglob("*") if p.is_file()}


def test_alternate_object_store_fails_closed(project_factory, tmp_path):
    project = project_factory()
    (project / ".git/objects/info/alternates").write_text(str(tmp_path), encoding="utf-8")
    assert codes(payload(cli(project), 2)) == ["GIT_INSPECTION_FAILED"]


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
    assert filesystem.FILE_COUNT == 10_000 and engine.TOTAL_LIMIT == 100 * 1024 * 1024
    monkeypatch.setattr(filesystem, "FILE_COUNT", 2)
    assert engine.validate_project(project).finish()[0] == 0
    (project / "artifacts/excess.yaml").write_bytes(b"not valid: [")
    code, data = engine.validate_project(project).finish()
    assert code == 1 and codes(data) == ["INPUT_COUNT_LIMIT"] and data["summary"]["files"] == 0
    (project / "artifacts/excess.yaml").unlink()
    inputs = [project / "reqspindle.yaml", *sorted((project / "artifacts").iterdir())]
    size = sum(path.stat().st_size for path in inputs)
    monkeypatch.setattr(engine, "TOTAL_LIMIT", size)
    assert engine.validate_project(project).finish()[0] == 0
    monkeypatch.setattr(engine, "TOTAL_LIMIT", size - 1)
    code, data = engine.validate_project(project).finish()
    assert code == 1 and codes(data) == ["INPUT_TOTAL_LIMIT"] and data["summary"]["files"] == 1


def test_overflow_preserves_diagnostic_order():
    from reqspindle.report import Report

    def emit(items):
        report = Report()
        for i in items:
            report.add("YAML_INVALID", {"source": "local", "path": f"{i:04}.yaml"})
        return report.finish()[1]["diagnostics"]

    assert len(emit(range(1000))) == 1000
    assert emit(range(1000))[-1]["code"] == "YAML_INVALID"
    expected = emit(range(1001))
    assert expected == emit(reversed(range(1001)))
    assert expected[-1]["code"] == "DIAGNOSTIC_LIMIT" and expected[-2]["location"]["path"] == "0998.yaml"


@pytest.mark.parametrize("filename", ["reqspindle.yaml", "artifacts/health-check.md"])
def test_unreadable_inputs(project_factory, filename):
    project = project_factory()
    file = project / filename
    prior = file.stat().st_mode
    file.chmod(0)
    try:
        try:
            with file.open("rb"):
                pass
        except PermissionError:
            pass
        else:
            pytest.skip("Runner cannot enforce unreadability with POSIX mode bits")
        data = payload(cli(project), 2)
        assert codes(data) == ["INPUT_UNREADABLE"]
        assert data["diagnostics"][0]["location"]["path"] == filename
    finally:
        file.chmod(prior)


def test_git_excludes_are_not_ambient(project_factory):
    project = project_factory()
    (project / ".git/info/exclude").write_text("extra\n", encoding="utf-8")
    (project / "extra").touch()
    assert payload(cli(project), 0)["sources"][0]["workspace"] == "dirty"


def test_warning_only_report_is_success():
    from reqspindle.report import Report

    report = Report()
    report.add("YAML_INVALID", severity="warning")
    exit_code, data = report.finish()
    assert exit_code == 0
    assert data["summary"]["warnings"] == 1 and data["summary"]["errors"] == 0
