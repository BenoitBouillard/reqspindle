"""RSP-TST-056 command-specific 0.3 configuration and legacy dispatch."""

import json
from pathlib import Path
import subprocess
import sys
import sysconfig

import pytest

from conftest import cli, commit


def policies(project):
    scripts = Path(sysconfig.get_path("scripts"))
    executable = scripts / ("reqspindle.exe" if sys.platform == "win32" else "reqspindle")
    return subprocess.run([executable, "policies", "--project", project, "--format", "json"],
                          capture_output=True, check=False)


def test_portal_semantics_do_not_change_engineering_results(project_factory):
    project = project_factory()
    config = project / "reqspindle.yaml"
    original = config.read_text(encoding="utf-8")
    released = policies(project)
    assert released.returncode == 0
    config.write_text(original.replace('"0.1"', '"0.3"') +
                      "\nportal:\n  publication:\n    policy: bogus\n  unknown: true\n",
                      encoding="utf-8")
    commit(project)
    assert cli(project).returncode == 0
    candidate = policies(project)
    assert candidate.returncode == 0
    assert candidate.stdout == released.stdout


@pytest.mark.parametrize(("version", "extra", "code"), [
    ("0.3", "portal: []", "CONFIG_INVALID"),
    ("0.3", "unknown: true", "CONFIG_INVALID"),
    ("0.3", "portal:\n  same: true\n  same: false", "YAML_INVALID"),
    ("0.2", "portal: {}", "CONFIG_INVALID"),
    ("0.4", "portal: []", "CONFIG_VERSION_UNSUPPORTED"),
])
def test_config_rejection_and_version_order(project_factory, version, extra, code):
    project = project_factory(initialize=False)
    config = project / "reqspindle.yaml"
    original = config.read_text(encoding="utf-8")
    config.write_text(original.replace('"0.1"', f'"{version}"') + "\n" + extra,
                      encoding="utf-8")
    for run in (policies, cli):
        proc = run(project)
        assert proc.returncode == 1
        assert proc.stderr == b""
        assert [row["code"] for row in json.loads(proc.stdout)["diagnostics"]] == [code]


@pytest.mark.parametrize("authored", [
    {"publication": {"policy": "unknown"}},
    {"source_links": {"file_url": "https://{source}.invalid/{revision}/{path}"}},
    {"source_links": {"file_url": "https://example.invalid/{revision}?{path}=x"}},
    {"resources": {"include": ["../*.png"]}},
    {"presentation": {"page_size": 50.0}},
])
def test_invalid_authored_options_are_not_repaired_by_cli(authored):
    from reqspindle.configuration import CommonConfiguration
    from reqspindle.portal.options import PortalOverrides, resolve_portal_options
    from reqspindle.report import Problem

    common = CommonConfiguration("0.3", {"portal": authored}, 0)
    with pytest.raises(Problem, match="PORTAL_CONFIG_INVALID"):
        resolve_portal_options(common, PortalOverrides(policy="validated"))


@pytest.mark.parametrize(("authored", "allowed"), [
    ({}, True),
    ({"output_dir": "build/portal", "publication": {"policy": "integrity_valid", "require_clean": False},
      "source_links": {"file_url": "https://example.invalid/{revision}/{path}",
                       "revision_url": "https://example.invalid/{revision}"}}, True),
    ({"project_id": "12345678-0000-4000-8000-000000000001"}, False),
    ({"presentation": {"theme": "light"}}, False),
    ({"resources": {"include": ["docs/*.png"]}}, False),
    ({"resources": {"include": ["docs/diagram.png"]}}, True),
    ({"publication": {"require_clean": "yes"}}, False),
    ({"source_links": {"unknown": "https://example.invalid/"}}, False),
    ({"output_dir": " "}, False),
])
def test_shipped_schema_agrees_with_cli_on_portal_scope(project_factory, tmp_path, authored, allowed):
    from jsonschema import Draft202012Validator
    import yaml

    from reqspindle.schema import portal_schema, validator
    from test_portal_build import build

    project = project_factory()
    config = project / "reqspindle.yaml"
    document = yaml.safe_load(config.read_text(encoding="utf-8"))
    document.update(config_version="0.3", portal=authored)
    schema = portal_schema("project-config-0.3")
    Draft202012Validator.check_schema(schema)
    assert validator(schema).is_valid(document) is allowed
    config.write_text(yaml.safe_dump(document), encoding="utf-8")
    if allowed and sys.platform not in {"linux", "darwin"}:
        return
    output = tmp_path / "portal"
    status, report = build(project, output)
    if allowed:
        assert status == 0, report
        assert output.is_dir()
    else:
        assert status == 2, report
        assert report["generation"]["status"] == "not_run"
        assert [row["code"] for row in report["diagnostics"]["portal"]] == ["PORTAL_CONFIG_INVALID"]
        assert not output.exists()


def test_source_url_and_origin_projection():
    from reqspindle.configuration import CommonConfiguration
    from reqspindle.portal.options import PortalOverrides, resolve_portal_options, source_link

    template = "https://example.invalid/{revision}/{path}"
    assert source_link(template, source="example", revision="abc", path="docs/a b#é.md") == (
        "https://example.invalid/abc/docs/a%20b%23%C3%A9.md"
    )
    authored = {"publication": {"policy": "integrity_valid", "require_clean": False},
                "source_links": {"file_url": template}}
    common = CommonConfiguration("0.3", {"portal": authored}, 0)
    result = resolve_portal_options(common, PortalOverrides(policy="diagnostic_allowed"))
    assert result["publication.policy"] == {"origin": "cli", "value": "diagnostic_allowed"}
    assert result["publication.require_clean"] == {"origin": "project", "value": False}
    assert result["output_dir"] == {"origin": "built_in", "value": "build/portal"}
