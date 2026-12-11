import json
import os
from pathlib import Path
import shutil
import subprocess
import sysconfig

import pytest

ROOT = Path(__file__).resolve().parents[1]


def git(project, *args):
    return subprocess.check_output(
        ["git", "-C", str(project), *args], stderr=subprocess.PIPE, text=True,
    ).strip()


def commit(project):
    git(project, "add", "--all")
    git(project, "-c", "user.name=ReqSpindle Tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Fixture")


@pytest.fixture
def project_factory(tmp_path):
    def make(example="minimal", *, committed=True, initialize=True, name="project"):
        root = tmp_path / name
        shutil.copytree(ROOT / "examples" / example, root)
        if initialize:
            git(root, "init", "-q")
            git(root, "config", "maintenance.auto", "false")
            git(root, "config", "gc.auto", "0")
            git(root, "config", "core.autocrlf", "false")
            if committed:
                commit(root)
        return root

    return make


def cli(project, *args, cwd=None, json_mode=True, env=None):
    scripts = Path(sysconfig.get_path("scripts"))
    executable = scripts / ("reqspindle.exe" if os.name == "nt" else "reqspindle")
    command = [str(executable), "validate", "--project", str(project)]
    if json_mode:
        command += ["--format", "json"]
    return subprocess.run(command + list(args), cwd=cwd or project.parent, env=env,
                          capture_output=True, check=False)


def payload(process, expected):
    from reqspindle.schema import SCHEMAS, validator

    assert process.returncode == expected, (process.stdout, process.stderr)
    assert process.stderr == b""
    data = json.loads(process.stdout)
    validator(SCHEMAS["report"]).validate(data)
    assert data["status"] == ("success", "invalid", "failure")[expected]
    assert (data["graph"] is None) == bool(expected)
    assert process.stdout == (
        json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode()
    return data


def codes(data):
    return [item["code"] for item in data["diagnostics"]]
