"""Installed-wheel assertions for RSP-TST-034/036/037/038/040/048/059/120."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import quote

import pytest

from conftest import cli, commit, git
from test_portal_build import build

pytestmark = pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="POSIX portal output")


def records(output):
    return json.loads((output / "generation.json").read_bytes())["input"]


def route(identity):
    return "artifacts/" + sha256(identity.encode()).hexdigest() + ".html"


@pytest.mark.parametrize("example", ["all-types", "minimal"])
def test_source_and_catalogues(project_factory, tmp_path, example):
    project = project_factory(example)
    before = {path.relative_to(project): path.read_bytes()
              for path in project.rglob("*") if path.is_file() and ".git" not in path.relative_to(project).parts}
    source_commit = git(project, "rev-parse", "HEAD")
    expected = json.loads(cli(project).stdout)
    output = tmp_path / "portal"
    status, complete = build(project, output, "--require-publishable")
    assert status == 0, complete
    assert git(project, "rev-parse", "HEAD") == source_commit
    assert git(project, "status", "--short") == ""
    assert {path.relative_to(project): path.read_bytes() for path in project.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(project).parts} == before
    facts = records(output)
    assert facts["graph"] == expected["graph"]
    assert facts["diagnostics"] == expected["diagnostics"]
    assert facts["facts"]["validation"]["summary"] == expected["summary"]
    assert set(path.name for path in (output / "artifacts").glob("*.html")) == {
        Path(route(entry["record"]["id"])).name for entry in expected["graph"]["artifacts"]
    }
    for entry in expected["graph"]["artifacts"]:
        record = entry["record"]
        path = route(record["id"])
        detail = (output / path).read_text()
        assert record["id"] in detail
        assert "Field availability" in detail
        catalogue = (output / "catalogue" / record["type"] / "index.html").read_text()
        assert f'data-artifact-type="{record["type"]}"' in catalogue
        assert "data-catalogue-columns=" in catalogue
        assert '<table' not in catalogue
    if example == "all-types":
        assert len({row["record"]["type"] for row in expected["graph"]["artifacts"]}) == 10
        execution = (output / route("ALL-EXE-001")).read_text()
        assert 'href="https://example.invalid/synthetic-readiness-evidence"' in execution
        assert "2026-01-01T10:00:00Z" in execution and "ALL-TST-001" in execution
    else:
        assert 'data-artifact-type="test_execution"' in (output / "catalogue/test_execution/index.html").read_text()


def test_stable_detail_and_committed_provenance(project_factory, tmp_path):
    project = project_factory("all-types")
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text().replace('config_version: "0.1"', 'config_version: "0.3"') + """
portal:
  source_links:
    file_url: https://example.invalid/a/{revision}/{path}
    revision_url: https://example.invalid/commit/{revision}
""")
    commit(project)
    one, two = tmp_path / "one", tmp_path / "two"
    code, report = build(project, one)
    assert code == 0, report
    path = route("ALL-REQ-001")
    artifacts = project / "artifacts"
    renamed = artifacts / "café # &%.yaml"
    (artifacts / "catalogue.yaml").rename(renamed)
    renamed.write_text(renamed.read_text().replace("title: Report readiness\n", "title: Renamed\n"))
    code, report = build(project, two)
    assert code == 0, report
    physical_name = next(artifacts.iterdir()).name
    revision = git(project, "rev-parse", "HEAD")
    detail = (two / path).read_text()
    assert (one / path).is_file()
    assert "<h1>Renamed</h1>" in detail
    assert f'https://example.invalid/a/{revision}/artifacts/{quote(physical_name, safe="")}' in detail
    assert f'https://example.invalid/commit/{revision}' in detail
    assert "The committed source may differ from the working tree." in detail
    assert str(project) not in detail


def test_destination_rejection_and_exclusive_writer(project_factory, tmp_path):
    project = project_factory("all-types")
    matching_new = project / "artifacts" / "new.yaml"
    alias = tmp_path / "alias"
    alias.symlink_to(project, target_is_directory=True)
    for path in (matching_new, project / ".git" / "portal", alias / "new"):
        status, report = build(project, path)
        assert status == 2, report
        assert not path.exists()
    output = tmp_path / "portal"
    output.mkdir()
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda _: build(project, output), range(2)))
    assert sorted(code for code, _ in results) == [0, 2]
    assert (output / "manifest.json").is_file()
