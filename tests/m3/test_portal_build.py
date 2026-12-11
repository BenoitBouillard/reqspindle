"""RSP-TST-049/050/052/056/057/059/062 public build boundary."""

import json
from pathlib import Path
import subprocess
import sys
import sysconfig

import pytest


def build(project, output, *options):
    executable = Path(sysconfig.get_path("scripts")) / ("reqspindle.exe" if sys.platform == "win32" else "reqspindle")
    result = subprocess.run([executable, "build", "--project", project, "--output-dir", output,
                             "--format", "json", *options], capture_output=True, check=False)
    return result.returncode, json.loads(result.stdout)


pytestmark = pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="POSIX portal output")


def test_build_is_repeatable_and_keeps_occupied_output(project_factory, tmp_path):
    project = project_factory()
    one, two = tmp_path / "one", tmp_path / "two"
    code, report = build(project, one, "--allow-dirty")
    assert code == 0, report
    assert report["generation"]["mode"] == "engineering"
    assert report["publication"]["eligible"]
    assert build(project, two, "--allow-dirty") == (code, report)
    assert {p.relative_to(one): p.read_bytes() for p in one.rglob("*") if p.is_file()} == {
        p.relative_to(two): p.read_bytes() for p in two.rglob("*") if p.is_file()
    }
    sentinel = one / "index.html"
    prior = sentinel.read_bytes()
    code, report = build(project, one)
    assert code == 2 and not report["publication"]["eligible"]
    assert sentinel.read_bytes() == prior
    assert not (two / "workspace").exists()


def test_invalid_configuration_prevents_generation(project_factory, tmp_path):
    project = project_factory()
    (project / "reqspindle.yaml").write_text('config_version: "0.3"\nproject: Demo\nsources: []\n')
    output = tmp_path / "out"
    code, report = build(project, output, "--allow-dirty", "--publication-policy", "diagnostic_allowed")
    assert code == 2 and report["generation"]["status"] == "not_run"
    assert report["validation"]["status"] == "invalid"
    assert not output.exists()


def test_normal_invalid_input_produces_diagnostic_portal(project_factory, tmp_path):
    project = project_factory()
    (project / "artifacts" / "bad.yaml").write_text("[ broken")
    output = tmp_path / "out"
    code, report = build(project, output, "--require-publishable", "--allow-dirty")
    assert code == 1, report
    assert report["generation"]["mode"] == "diagnostic_only"
    assert not report["validation"]["graph_available"]
    assert (output / "manifest.json").is_file()
    assert not (output / "artifacts").exists()
