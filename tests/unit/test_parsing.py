"""RSP-TST-003, 004, 006, 012, 014 and focused limit checks."""

import copy

import pytest

from reqspindle.graph import Collection, envelope, structural_error
from reqspindle.parsing import parse
from reqspindle.report import Problem, Report

REQUIREMENT = {
    "id": "DEMO-REQ-001", "type": "requirement", "title": "Title",
    "status": "draft", "description": "Description",
}


def test_markdown_and_yaml_normalize_identically():
    metadata = b"schema_version: '0.1'\nartifacts:\n  - id: DEMO-REQ-001\n"
    markdown = b"---\n" + metadata + b"---\nTitle\n"
    yaml = metadata + b"    body: |\n      Title\n"
    assert parse(markdown, True) == parse(markdown.replace(b"\n", b"\r\n"), True) == parse(yaml)
    assert parse(b"---\n" + metadata + b"---", True)["artifacts"][0]["body"] == ""


@pytest.mark.parametrize(("raw", "markdown", "code"), [
    (b"\xff", False, "INPUT_ENCODING_INVALID"),
    (b"\xef\xbb\xbfyes", False, "INPUT_ENCODING_INVALID"),
    (b"x: y\nx: z", False, "YAML_INVALID"),
    (b"true: str", False, "YAML_INVALID"),
    (b"x:", False, "YAML_INVALID"),
    (b"x: !!str value", False, "YAML_INVALID"),
    (b"x: !custom value", False, "YAML_INVALID"),
    (b"---\nx\n---\ny", False, "YAML_INVALID"),
    (b"x: &a foo", False, "YAML_INVALID"),
    (b"x: *a", False, "YAML_INVALID"),
    (b"'<<': foo", False, "YAML_INVALID"),
    (b".Inf", False, "YAML_INVALID"),
    (b"1e500", False, "YAML_INVALID"),
    (b"front matter", True, "MARKDOWN_INVALID"),
    (b"---\nartifacts: []", True, "MARKDOWN_INVALID"),
    (b"---\nartifacts: [{}, {}]\n---", True, "MARKDOWN_INVALID"),
    (b"---\nartifacts: [{body: hello}]\n---", True, "MARKDOWN_INVALID"),
    (b"---\nartifacts: [\n---", True, "YAML_INVALID"),
])
def test_strict_input_errors(raw, markdown, code):
    with pytest.raises(Problem, match=f"^{code}$"):
        parse(raw, markdown)


def test_scalars_and_exact_depth():
    assert parse(b"[on, 2026-01-01, true, null, 2, 1.5, 'true', 01]") == [
        "on", "2026-01-01", True, None, 2, 1.5, "true", "01",
    ]
    assert parse(b"[" * 50 + b"0" + b"]" * 50)
    with pytest.raises(Problem, match="INPUT_DEPTH_LIMIT"):
        parse(b"[" * 51 + b"0" + b"]" * 51)


@pytest.mark.parametrize(("suffix", "expected"), [
    ("001", None), ("999", None), ("1000", None),
    ("01", "ARTIFACT_ID_INVALID"), ("000", "ARTIFACT_ID_INVALID"),
    ("0001", "ARTIFACT_ID_INVALID"), ("001\n", "ARTIFACT_ID_INVALID"),
    ("001 ", "ARTIFACT_ID_INVALID"),
])
def test_canonical_identity(suffix, expected):
    assert structural_error({**REQUIREMENT, "id": f"DEMO-REQ-{suffix}"}, {"DEMO"}) == expected


def test_structural_precedence_and_version():
    with pytest.raises(Problem, match="ARTIFACT_VERSION_UNSUPPORTED"):
        envelope({"schema_version": "9.0", "artifacts": [None]})
    assert structural_error({"type": "custom"}, {"DEMO"}) == "ARTIFACT_TYPE_UNKNOWN"
    assert structural_error({"type": "actor", "id": "demo-REQ-001"}, {"DEMO"}) == "ARTIFACT_ID_INVALID"
    assert structural_error({"type": "actor", "id": "DEMO-REQ-001"}, {"DEMO"}) == "ARTIFACT_ID_INVALID"
    assert structural_error(REQUIREMENT, {"OTHER"}) == "NAMESPACE_NOT_ALLOWED"
    assert structural_error({k: v for k, v in REQUIREMENT.items() if k != "title"},
                            {"DEMO"}) == "ARTIFACT_SCHEMA_INVALID"
    assert structural_error({**REQUIREMENT, "relationships": [
        {"type": "addresses", "target": "demO-UC-000"},
    ]}, {"DEMO"}) == "ARTIFACT_SCHEMA_INVALID"


def test_execution_formats():
    execution = {
        **REQUIREMENT, "type": "test_execution", "id": "DEMO-EXE-001", "outcome": "pass",
        "test_definition_commit": "a" * 40, "executed_at": "2026-01-01T10:00:00Z",
        "evidence": "https://example.invalid/evidence",
        "configuration": {"software": [{"key": "minimal", "commit": "a" * 40}]},
        "relationships": [{"type": "executes", "target": "DEMO-TST-001"}],
    }
    assert structural_error(execution, {"DEMO"}) is None
    for field, value in (("executed_at", "yesterday"), ("evidence", "not a URI")):
        assert structural_error({**execution, field: value}, {"DEMO"}) == "ARTIFACT_SCHEMA_INVALID"


def test_relationship_errors_and_precedence():
    loc = {"source": "demo", "path": "artifacts.yaml"}
    report = Report()
    collection = Collection(report, {"DEMO"})
    edges = [dict(type=kind, target=target) for kind, target in [
        ("other", "DEMO-REQ-009"), ("executes", "DEMO-REQ-009"),
        ("derives_from", "DEMO-REQ-001"), ("derives_from", "DEMO-REQ-002"),
        ("derives_from", "DEMO-REQ-003"), ("derives_from", "DEMO-REQ-004"),
        ("allocated_to", "DEMO-REQ-004"), ("derives_from", "DEMO-REQ-005"),
        ("derives_from", "DEMO-REQ-005"),
    ]]
    other = {**REQUIREMENT, "id": "DEMO-REQ-004"}
    case = {**REQUIREMENT, "id": "DEMO-TST-001", "type": "test_case",
            "method": "manual", "level": "unit", "steps": ["Run"], "expected": ["Pass"],
            "relationships": []}
    collection.add([
        {**REQUIREMENT, "relationships": edges},
        {**REQUIREMENT, "id": "DEMO-REQ-003", "title": None},
        other, copy.copy(other),
        {**REQUIREMENT, "id": "DEMO-REQ-005"},
        {**REQUIREMENT, "id": "DEMO-REQ-002", "type": "actor"},
        case,
    ], loc)
    collection.resolve()
    _, data = report.finish()
    diagnostics = [d for d in data["diagnostics"] if d["artifact_id"] == "DEMO-REQ-001"]
    assert sorted(d["code"] for d in diagnostics) == sorted([
        "RELATION_TYPE_UNKNOWN", "RELATION_ENDPOINT_INVALID", "RELATION_SELF_LINK",
        "RELATION_TARGET_INVALID", "RELATION_TARGET_INVALID", "RELATION_TARGET_AMBIGUOUS",
        "RELATION_TARGET_AMBIGUOUS", "RELATION_DUPLICATE",
    ])
    duplicate = next(d for d in data["diagnostics"] if d["code"] == "DUPLICATE_ID")
    assert duplicate["location"] == loc and duplicate["related_locations"] == [loc]
    assert any(d["code"] == "RELATION_CARDINALITY_INVALID" for d in data["diagnostics"])


@pytest.mark.parametrize("name", ["NUL", "NUL.yaml", "COM¹.txt", "CONOUT$", "report:stream", "path.",
                                  "path ", "sub\\path", "sub/path"])
def test_windows_native_path_spelling_is_inert(name):
    from reqspindle.filesystem import safe_windows_entry

    assert not safe_windows_entry(name)
    assert safe_windows_entry("report[1].yaml")
