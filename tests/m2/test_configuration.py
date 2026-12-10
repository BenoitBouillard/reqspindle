"""WP2 contract checks for RSP-TST-020, RSP-TST-021 and RSP-TST-026."""

import json

import pytest

from reqspindle.configuration import resolve_configuration
from reqspindle.evaluation import Evaluation
from reqspindle.filesystem import open_directory
from reqspindle.rules import catalogue
from reqspindle.schema import VERSIONED_SCHEMAS, validator


def test_catalogue_agrees_with_normative_metadata():
    data = {"rules_version": "0.1", "tool_version": "0.1.0", "status": "success",
            "rules": catalogue(), "diagnostics": []}
    schema = VERSIONED_SCHEMAS["rules", "0.1"]
    validator(schema).validate(data)
    expected = schema["properties"]["rules"]["oneOf"][0]["items"]["properties"]["code"]["enum"]
    assert [row["code"] for row in data["rules"]] == sorted(expected)


def resolve(path, document):
    (path / "reqspindle.yaml").write_text(json.dumps(document), encoding="utf-8")
    run = Evaluation()
    with open_directory(path) as root:
        run.configuration = resolve_configuration(root, run)
    return run


def config(revision):
    return {"config_version": revision, "project": "Example",
            "sources": [{"key": "test", "path": ".", "namespaces": ["SYS"], "include": ["absent/*.yaml"]}]}


def test_resolution_without_git_or_artifacts(tmp_path):
    old = resolve(tmp_path, config("0.1")).configuration
    new = resolve(tmp_path, config("0.2")).configuration
    assert old.settings == new.settings
    assert old.waivers == new.waivers == []
    document = config("0.2")
    document["policies"] = {
        "ACTOR_UNUSED": {"severity": "info", "by_status": {"approved": "off"}},
        "APPROVED_REQUIREMENT_FROM_UNAPPROVED": {"by_status": {"draft": "error"}},
    }
    resolved = resolve(tmp_path, document).configuration
    settings = {row["rule"]: row["settings"] for row in resolved.settings}
    assert settings["ACTOR_UNUSED"][0] == {
        "status": "draft", "origin": "global", "severity": "info", "bypass_context": True,
    }
    assert settings["ACTOR_UNUSED"][2] == {
        "status": "approved", "origin": "status", "severity": "off", "bypass_context": False,
    }
    assert settings["APPROVED_REQUIREMENT_FROM_UNAPPROVED"] == [{
        "status": "approved", "origin": "built_in", "severity": "warning", "bypass_context": False,
    }]
    validator(VERSIONED_SCHEMAS["policies", "0.1"]).validate({
        "policies_version": "0.1", "tool_version": "0.1.0", "status": "success",
        "project": resolved.project, "effective_policies": resolved.settings,
        "waivers": resolved.waivers, "diagnostics": [],
    })


@pytest.mark.parametrize(("changes", "code"), [
    ({"config_version": "9", "sources": None}, "CONFIG_VERSION_UNSUPPORTED"),
    ({"policies": {"WAIVER_UNUSED": {"by_status": {"draft": "off"}}}}, "CONFIG_INVALID"),
    ({"waivers": [{"rule": "ACTOR_UNUSED", "artifact": "SYS-REQ-001", "rationale": "x"}]}, "CONFIG_INVALID"),
    ({"waivers": [{"rule": "ACTOR_UNUSED", "artifact": "SYS-ACT-001", "rationale": "x"}] * 2}, "CONFIG_INVALID"),
])
def test_config_rejection_is_atomic(tmp_path, changes, code):
    run = resolve(tmp_path, {**config("0.2"), **changes})
    assert run.configuration is None
    assert [item["code"] for item in run.diagnostics] == [code]


@pytest.mark.parametrize("waiver", [
    {"rule": "WAIVER_UNUSED", "artifact": "SYS-REQ-001", "rationale": "Temporary."},
    {"rule": "DECOMPOSITION_CYCLE", "artifact": "SYS-REQ-001", "rationale": "Temporary."},
    {"rule": "ACTOR_UNUSED", "artifact": "SYS-ACT-001", "rationale": " \t"},
    {"rule": "ACTOR_UNUSED", "artifact": "SYS-ACT-001", "rationale": "Justified.", "expiry": "tomorrow"},
    {"rule": "ACTOR_UNUSED", "artifact": "SYS-ACT-001", "rationale": "Justified.",
     "relationship": {"type": "involves", "target": "SYS-ACT-002"}},
    {"rule": "APPROVED_REQUIREMENT_FROM_UNAPPROVED", "artifact": "SYS-REQ-001", "rationale": "Justified."},
    {"rule": "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", "artifact": "SYS-REQ-001", "rationale": "Justified.",
     "relationship": {"type": "derives_from", "target": "SYS-ACT-002"}},
])
def test_forbidden_waiver_forms(tmp_path, waiver):
    run = resolve(tmp_path, {**config("0.2"), "waivers": [waiver]})
    assert run.configuration is None
    assert [item["code"] for item in run.diagnostics] == ["CONFIG_INVALID"]


def test_foreign_waiver_identity_resolves_without_existence_check(tmp_path):
    waivers = [
        {"rule": "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", "artifact": "OTHER-REQ-001",
         "relationship": {"type": "allocated_to", "target": "OTHER-CMP-002"}, "rationale": "Preserve."},
        {"rule": "ACTOR_UNUSED", "artifact": "OTHER-ACT-001", "rationale": "Also preserve."},
    ]
    run = resolve(tmp_path, {**config("0.2"), "waivers": list(reversed(waivers))})
    assert run.configuration.waivers == waivers


@pytest.mark.parametrize(("code", "field", "value"), [
    ("DUPLICATE_ID", "configurable", True), ("DUPLICATE_ID", "by_status", True),
    ("DUPLICATE_ID", "waivable", True), ("DUPLICATE_ID", "unit", "project"),
    ("DUPLICATE_ID", "category", "waiver"), ("DUPLICATE_ID", "defaults", []),
    ("WAIVER_UNUSED", "by_status", True), ("WAIVER_UNUSED", "waivable", True),
    ("ACTOR_UNUSED", "configurable", False), ("ACTOR_UNUSED", "by_status", False),
    ("ACTOR_UNUSED", "waivable", False), ("ACTOR_UNUSED", "unit", "relationship"),
    ("ACTIVE_ARTIFACT_REFERENCES_OBSOLETE", "category", "completeness"),
])
def test_rule_catalogue_schema_rejects_incorrect_metadata(code, field, value):
    data = {"rules_version": "0.1", "tool_version": "0.2.0", "status": "success",
            "rules": catalogue(), "diagnostics": []}
    schema = validator(VERSIONED_SCHEMAS["rules", "0.1"])
    schema.validate(data)
    next(row for row in data["rules"] if row["code"] == code)[field] = value
    assert not schema.is_valid(data)


@pytest.mark.parametrize("waivers", [
    [{"rule": "WAIVER_UNUSED", "artifact": "DEMO-REQ-001", "rationale": "Forbidden."}],
    [{"rule": "ACTOR_UNUSED", "artifact": "DEMO-REQ-001", "rationale": "Wrong type."}],
    [{"rule": "ACTOR_UNUSED", "artifact": "DEMO-ACT-001", "rationale": " "}],
    [{"rule": "ACTOR_UNUSED", "artifact": "DEMO-ACT-001", "rationale": "Duplicate."}] * 2,
])
def test_invalid_waivers_are_atomic_at_both_public_entry_points(project_factory, waivers):
    from harness import payload
    from test_cli_m2 import command

    project = project_factory()
    file = project / "reqspindle.yaml"
    text = file.read_text(encoding="utf-8").replace("0.1", "0.2")
    file.write_text(text + "\nwaivers: " + json.dumps(waivers) + "\n", encoding="utf-8")
    for name in ("policies", "validate"):
        data = payload(command(name, project, "--format", "json"), name, 1)
        assert [row["code"] for row in data["diagnostics"]] == ["CONFIG_INVALID"]
        assert [data[key] for key in ("project", "effective_policies", "waivers")] == [None] * 3
        if name == "validate":
            assert data["sources"] == [] and data["summary"]["files"] == 0
