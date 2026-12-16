"""Executable oracles for RSP-TST-205–208."""

import importlib.resources
import json
import os
from pathlib import Path
import stat
import subprocess
import sysconfig

import pytest
import yaml
from jsonschema import Draft202012Validator

from conftest import commit, git
from reqspindle import filesystem, next_id

PREFIXES = {
    "actor": "ACT", "use_case": "UC", "requirement": "REQ", "component": "CMP",
    "interface": "IFC", "decision": "ADR", "risk": "RSK", "test_case": "TST",
    "test_execution": "EXE", "release": "REL",
}


def config(root, includes=("inputs/*.yaml", "inputs/*.md"), namespaces=("DEMO",)):
    (root / "reqspindle.yaml").write_text(yaml.safe_dump({
        "config_version": "0.1", "project": "Example",
        "sources": [{"key": "project", "path": ".", "include": list(includes),
                     "namespaces": list(namespaces)}],
    }), encoding="utf-8")


@pytest.fixture
def project(tmp_path):
    root = tmp_path.resolve()
    (root / "inputs").mkdir()
    config(root)
    return root


def bundle(root, *ids, path="inputs/a.yaml"):
    (root / path).write_text(yaml.safe_dump({
        "schema_version": "0.1",
        "artifacts": [{"id": item, "type": "actor", "status": "obsolete"} for item in ids],
    }), encoding="utf-8")


def cli(root, *flags, kind="requirement", text=False, empty_path=True):
    scripts = Path(sysconfig.get_path("scripts"))
    executable = scripts / ("reqspindle.exe" if os.name == "nt" else "reqspindle")
    args = [str(executable), "next-id", "--project", str(root), "--type", kind]
    if not text:
        args += ["--format", "json"]
    env = dict(os.environ, PATH="") if empty_path else None
    return subprocess.run(args + list(flags), capture_output=True, env=env, cwd=root)


def checked(code, raw, expected, reason=None):
    assert code == expected, raw
    schema = importlib.resources.files("reqspindle").joinpath(
        "schemas", "next-id-report-0.1.schema.json"
    )
    validator = Draft202012Validator(json.loads(schema.read_bytes()))
    data = json.loads(raw)
    validator.validate(data)
    assert list(data) == list(validator.schema["properties"])
    assert raw == (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    assert len(raw) <= 65_536
    assert data["status"] == ("success", "incomplete", "failure")[code]
    assert data["inspection"]["scope"] == "configured_project_files"
    if reason:
        assert [row["code"] for row in data["diagnostics"]] == [reason]
        assert data["candidate_id"] is None
        if not data["inspection"]["complete"]:
            assert data["max_observed"] is None
    else:
        suffix = int(data["max_observed"]) + 1
        assert data["candidate_id"] == (
            f"{data['namespace']}-{PREFIXES[data['artifact_type']]}-{suffix:03}"
        )
    return data


def run(root, expected=0, reason=None, **options):
    result = cli(root, *options.pop("flags", ()), **options)
    assert result.stderr == b""
    return checked(result.returncode, result.stdout, expected, reason)


def direct(root, expected=0, reason=None, write=None):
    output = bytearray()

    def collect(data):
        output.extend(data)
        return len(data)

    code = next_id.command(root, "requirement", None, "json", write or collect)
    if write:
        return code
    return checked(code, bytes(output), expected, reason)


@pytest.mark.parametrize("kind,prefix", PREFIXES.items())
def test_205_selection(project, kind, prefix):
    alternate = "ACT" if prefix != "ACT" else "REQ"
    bundle(project, f"DEMO-{prefix}-007", f"DEMO-{prefix}-007",
           f"DEMO-{alternate}-999", f"OTHER-{prefix}-999", f"DEMO-{prefix}-0999")
    assert run(project, kind=kind)["candidate_id"] == f"DEMO-{prefix}-008"


def test_205_arithmetic_and_envelopes(project):
    assert run(project)["candidate_id"] == "DEMO-REQ-001"
    bundle(project)
    assert run(project)["max_observed"] == "0"
    (project / "inputs/b.md").write_text(
        '---\nschema_version: "0.1"\nartifacts:\n- id: DEMO-REQ-999\n'
        '  status: approved\n---\nMention DEMO-REQ-99999\n', encoding="utf-8",
    )
    assert run(project, flags=("--namespace", "DEMO"))["candidate_id"] == "DEMO-REQ-1000"
    bundle(project, "DEMO-REQ-" + "9" * 1001)
    assert run(project)["candidate_id"] == "DEMO-REQ-1" + "0" * 1001
    config(project, namespaces=("DEMO", "OTHER"))
    run(project, 2, "INVALID_INPUT")
    for namespace in ("demo", "UNKNOWN"):
        run(project, 2, "INVALID_INPUT", flags=("--namespace", namespace))
    assert run(project, flags=("--namespace", "OTHER"))["candidate_id"] == "OTHER-REQ-001"


def test_206_git_independence_and_nested_marker(project, monkeypatch):
    bundle(project, "DEMO-REQ-007")

    def unexpected(*args, **kwargs):
        pytest.fail("unexpected process creation or nested marker probe")

    before = cli(project)
    text_before = cli(project, text=True)
    (project / "inputs/.git").mkdir()
    marker_only = cli(project)
    assert marker_only.returncode == before.returncode == 0
    assert marker_only.stdout == before.stdout
    assert cli(project, text=True).stdout == text_before.stdout
    (project / "inputs/.git").rmdir()
    (project / "inputs/.GiT").mkdir()
    assert cli(project).stdout == before.stdout
    bundle(project, "DEMO-REQ-999", path="inputs/.GiT/history.yaml")
    bundle(project, "DEMO-REQ-999", path="inputs/ignored.txt")
    # Distinct base name: on a case-insensitive file system ignored.YAML would alias the later ignored.yaml.
    bundle(project, "DEMO-REQ-999", path="inputs/upper.YAML")
    after = cli(project)
    assert before.returncode == after.returncode == 0
    assert before.stdout == after.stdout
    assert json.loads(after.stdout)["candidate_id"] == "DEMO-REQ-008"
    assert text_before.stdout == cli(project, text=True).stdout == b"DEMO-REQ-008\n"
    config(project, ("inputs/*.yaml", "inputs/a.yaml", "inputs/*/*.yaml"))
    assert cli(project).stdout == before.stdout
    with monkeypatch.context() as patch:
        patch.setattr(subprocess, "Popen", unexpected)
        patch.setattr(os, "system", unexpected)
        patch.setattr(filesystem.Directory, "contains", unexpected)
        assert direct(project)["candidate_id"] == "DEMO-REQ-008"

    (project / "inputs/.GiT/history.yaml").unlink()
    (project / "inputs/.GiT").rmdir()
    git(project, "init", "-q")
    bundle(project, "DEMO-REQ-800")
    commit(project)
    branch = git(project, "symbolic-ref", "--short", "HEAD")
    git(project, "switch", "-c", "other")
    bundle(project, "DEMO-REQ-999")
    commit(project)
    git(project, "switch", branch)
    bundle(project, "DEMO-REQ-007")
    commit(project)
    bundle(project, "DEMO-REQ-900")
    git(project, "add", "inputs/a.yaml")
    bundle(project, "DEMO-REQ-007")
    bundle(project, "DEMO-REQ-088", path="outside.yaml")
    assert cli(project).stdout == before.stdout
    (project / ".gitignore").write_text("inputs/ignored.yaml\n", encoding="utf-8")
    bundle(project, "DEMO-REQ-009", path="inputs/ignored.yaml")
    bundle(project, "DEMO-REQ-010", path="inputs/untracked.yaml")
    assert run(project)["candidate_id"] == "DEMO-REQ-011"
    config(project, ("inputs/ignored.yaml",))
    assert run(project)["candidate_id"] == "DEMO-REQ-010"


@pytest.mark.parametrize("raw,path,reason", [
    (b"\xff", "inputs/a.yaml", "DECLARATION_UNRELIABLE"),
    (b'a: 1\na: 2\n', "inputs/a.yaml", "DECLARATION_UNRELIABLE"),
    (b"artifacts: [", "inputs/a.yaml", "DECLARATION_UNRELIABLE"),
    (b'---\nschema_version: "0.1"\nartifacts: []\n---\n', "inputs/a.md", "DECLARATION_UNRELIABLE"),
    (b'schema_version: "99"\nartifacts: []\n', "inputs/a.yaml", "DECLARATION_UNRELIABLE"),
    (b'schema_version: "0.1"\nartifacts: {}\n', "inputs/a.yaml", "DECLARATION_UNRELIABLE"),
    (b'schema_version: "0.1"\nartifacts: &bad []\n', "inputs/a.yaml", "DECLARATION_UNRELIABLE"),
    (b'schema_version: "0.1"\nartifacts: ' + b"[" * 50 + b"]" * 50,
     "inputs/a.yaml", "LIMIT_EXCEEDED"),
])
def test_207_strict_input(project, raw, path, reason):
    (project / path).write_bytes(raw)
    run(project, 1, reason)


@pytest.mark.parametrize("raw", [None, b"config_version: '99'\n", b"[]"])
def test_207_bad_config(project, raw):
    path = project / "reqspindle.yaml"
    if raw is None:
        path.unlink()
    else:
        path.write_bytes(raw)
    run(project, 2, "CURRENT_CONFIG_INVALID")


def test_207_unsafe_and_no_writes(project):
    bundle(project, "DEMO-REQ-007")
    target = project / "inputs/a.yaml"
    before = target.stat(), target.read_bytes()
    link = project / "inputs/b.yaml"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation unavailable")
    refused = cli(project)
    checked(refused.returncode, refused.stdout, 1, "INPUT_PATH_UNSAFE")
    (project / "inputs/.git").mkdir()
    repeat = cli(project)
    assert (repeat.returncode, repeat.stdout) == (refused.returncode, refused.stdout)
    assert target.stat().st_ino == before[0].st_ino and target.read_bytes() == before[1]
    assert link.is_symlink()
    if hasattr(os, "mkfifo"):
        link.unlink()
        os.mkfifo(link)
        run(project, 1, "INPUT_PATH_UNSAFE")
    redirected = project / "alias"
    redirected.symlink_to(project, target_is_directory=True)
    direct(redirected / "inputs", 2, "PROJECT_PATH_UNSAFE")


@pytest.mark.parametrize("limit", ["FILE_LIMIT", "TOTAL_LIMIT", "FILE_COUNT", "ENTRY_LIMIT",
                                  "INCLUDE_LIMIT", "SEGMENT_LIMIT", "EVENT_LIMIT", "TOTAL_EVENT_LIMIT"])
def test_207_budget_boundary(project, monkeypatch, limit):
    bundle(project, "DEMO-REQ-007")
    conf = (project / "reqspindle.yaml").read_bytes()
    artifact = (project / "inputs/a.yaml").read_bytes()
    event_counts = [sum(1 for _ in yaml.parse(data, Loader=yaml.BaseLoader))
                    for data in (conf, artifact)]
    exact = {"FILE_LIMIT": max(len(conf), len(artifact)),
             "TOTAL_LIMIT": len(conf) + len(artifact), "FILE_COUNT": 1,
             "ENTRY_LIMIT": 3, "INCLUDE_LIMIT": 2, "SEGMENT_LIMIT": 2,
             "EVENT_LIMIT": max(event_counts), "TOTAL_EVENT_LIMIT": sum(event_counts)}[limit]
    module = filesystem if hasattr(filesystem, limit) else next_id
    monkeypatch.setattr(module, limit, exact)
    expected = direct(project)
    assert expected["candidate_id"] == "DEMO-REQ-008"
    (project / "inputs/.gIt").write_text("ignored", encoding="utf-8")
    assert direct(project) == expected
    monkeypatch.setattr(module, limit, exact - 1)
    direct(project, 1, "LIMIT_EXCEEDED")


def test_207_exact_depth_and_read_only(project):
    path = project / "inputs/a.yaml"
    raw = b'schema_version: "0.1"\nartifacts: ' + b"[" * 49 + b"]" * 49
    path.write_bytes(raw)

    def state():
        return {entry.relative_to(project): (entry.stat().st_ino, entry.read_bytes())
                for entry in project.rglob("*") if entry.is_file()}

    before = state()
    assert run(project)["candidate_id"] == "DEMO-REQ-001"
    assert state() == before
    path.write_bytes(raw.replace(b"[]", b"[[]]"))
    before = state()
    run(project, 1, "LIMIT_EXCEEDED")
    assert state() == before


@pytest.mark.parametrize("stage", ["read", "enumerate"])
def test_207_io_failure(project, monkeypatch, stage):
    bundle(project, "DEMO-REQ-007")
    bundle(project, "DEMO-REQ-008", path="inputs/z.yaml")
    if stage == "read":
        original = next_id.Inspection.read

        def fail(self, root, path, remaining, observe):
            if path.endswith("z.yaml"):
                raise PermissionError
            return original(self, root, path, remaining, observe)

        monkeypatch.setattr(next_id.Inspection, "read", fail)
    else:
        original = filesystem.Directory.entries

        def fail(self):
            yield from original(self)
            if self.path.name == "inputs":
                raise PermissionError

        monkeypatch.setattr(filesystem.Directory, "entries", fail)
    direct(project, 2, "INPUT_IO_FAILED")


@pytest.mark.parametrize("change", ["config", "add", "delete", "replace", "root", "same_size"])
def test_208_state_changes(project, monkeypatch, change):
    bundle(project, "DEMO-REQ-007")
    original = next_id.Inspection.scan
    path = project / "inputs/a.yaml"

    def scan(self, expected=None, includes=None):
        if expected is not None:
            if change == "config":
                config(project, ("other/*.yaml",))
            elif change == "add":
                bundle(project, "DEMO-REQ-011", path="inputs/b.yaml")
            elif change == "delete":
                path.unlink()
            elif change == "replace":
                staged = path.with_suffix(".tmp")
                staged.write_bytes(path.read_bytes())
                staged.replace(path)
            elif change == "root":
                relocated = project.with_name(project.name + "-old")
                project.rename(relocated)
                project.mkdir()
            else:
                path.write_bytes(path.read_bytes().replace(b"007", b"008"))
        return original(self, expected, includes)

    monkeypatch.setattr(next_id.Inspection, "scan", scan)
    direct(project, 1, "OBSERVED_STATE_CHANGED")


def test_208_report_recovery(project, monkeypatch, capsys):
    bundle(project, "DEMO-REQ-007")
    output = bytearray()
    attempts = 0

    def before(data):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise OSError
        output.extend(data)
        return len(data)

    recovered = checked(direct(project, write=before), output, 2, "REPORT_FAILED")
    assert recovered["namespace"] is None and not recovered["inspection"]["complete"]

    output.clear()

    def partial(data):
        if output:
            raise OSError
        output.extend(data[:8])
        return 8

    assert direct(project, write=partial) == 2
    assert output == b'{"report'
    assert "REPORT_FAILED" in capsys.readouterr().err

    original = next_id.json_bytes

    def fail_construction(report):
        if report["status"] == "success":
            raise ValueError
        return original(report)

    monkeypatch.setattr(next_id, "json_bytes", fail_construction)
    retained = direct(project, 2, "REPORT_FAILED")
    assert retained["inspection"]["complete"] and retained["max_observed"] == "7"


def test_208_wire_boundaries(project, monkeypatch):
    bundle(project, "DEMO-REQ-007")
    report = direct(project)
    data = next_id.json_bytes(report)
    monkeypatch.setattr(next_id, "REPORT_LIMIT", len(data))
    assert direct(project) == report
    # A real oversized candidate can still deliver a much smaller recovery report.
    bundle(project, "DEMO-REQ-" + "9" * 1000)
    monkeypatch.setattr(next_id, "REPORT_LIMIT", 800)
    result = direct(project, 2, "REPORT_FAILED")
    assert result["inspection"]["complete"] and result["max_observed"] is None
    inspection = next_id.Inspection(project, "requirement", None)
    _, oversized = inspection.report("DECLARATION_UNRELIABLE", "x" * 1000)
    assert json.loads(next_id.bounded_json(oversized))["diagnostics"] == [
        {"code": "DECLARATION_UNRELIABLE", "message": next_id.MESSAGES["DECLARATION_UNRELIABLE"][1]}
    ]

    schema = importlib.resources.files("reqspindle").joinpath(
        "schemas", "next-id-report-0.1.schema.json"
    )
    validator = Draft202012Validator(json.loads(schema.read_bytes()))
    assert not validator.is_valid(dict(report, snapshots=[]))
    assert not validator.is_valid(dict(report, status="incomplete"))
    assert not validator.is_valid(dict(report, inspection=dict(report["inspection"], complete=False)))
    assert not validator.is_valid(dict(oversized, diagnostics=oversized["diagnostics"] * 33))


def test_208_exact_wire_byte_ceiling(project):
    bundle(project, "DEMO-REQ-100")
    baseline = cli(project)
    assert baseline.returncode == 0
    # Each added suffix digit contributes one byte to the candidate and one
    # to max_observed. Exercise the largest attainable ASCII success frame.
    digits = 3 + (65_536 - len(baseline.stdout)) // 2
    suffix = "1" + "0" * (digits - 1)
    bundle(project, "DEMO-REQ-" + suffix)
    exact = cli(project)
    assert exact.returncode == 0
    assert 65_535 <= len(exact.stdout) <= 65_536
    result = json.loads(exact.stdout)
    assert result["max_observed"] == suffix
    assert result["candidate_id"] == f"DEMO-REQ-{suffix[:-1]}1"
    bundle(project, "DEMO-REQ-" + suffix + "0")
    overflow = cli(project)
    failure = checked(overflow.returncode, overflow.stdout, 2, "REPORT_FAILED")
    assert failure["max_observed"] == suffix + "0" and failure["inspection"]["complete"]


@pytest.mark.skipif(os.name != "nt", reason="Requires a native Windows junction")
def test_207_installed_windows_junction(project, tmp_path):
    outside = tmp_path.resolve().with_name(tmp_path.name + "-outside")
    outside.mkdir()
    artifact = outside / "secret.yaml"
    bundle(outside, "DEMO-REQ-999", path=artifact.name)
    bundle(project, "DEMO-REQ-007")
    config(project, includes=("inputs/*.yaml", "inputs/*/*.yaml"))
    assert run(project)["candidate_id"] == "DEMO-REQ-008"

    junction = project / "inputs" / "redirect"
    subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(junction), str(outside)],
                   cwd=project, check=True, capture_output=True)
    assert junction.lstat().st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT

    def snapshot():
        return (sorted(path.name for path in project.iterdir()),
                sorted(path.name for path in junction.parent.iterdir()),
                sorted(path.name for path in outside.iterdir()),
                junction.lstat().st_ino,
                [(path.stat().st_ino, path.read_bytes()) for path in (
                    artifact, project / "reqspindle.yaml", project / "inputs/a.yaml",
                )])

    before = snapshot()
    refused = run(project, 1, "INPUT_PATH_UNSAFE")
    assert refused["max_observed"] is None
    reason = refused["diagnostics"][0]["message"]
    assert "inputs/redirect" in reason and "secret.yaml" not in reason
    assert snapshot() == before
    junction.rmdir()
    assert run(project)["candidate_id"] == "DEMO-REQ-008"
