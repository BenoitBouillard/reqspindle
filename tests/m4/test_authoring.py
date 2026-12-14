"""M4 authoring oracles for RSP-TST-217/218/228/232."""

from collections import Counter
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig

import pytest
import yaml

from reqspindle.engine import collect_graph
from reqspindle.evaluation import Evaluation, ResolvedConfiguration
from reqspindle.filesystem import open_directory
from reqspindle.graph import structural_error


REQ = dict(type="requirement", id="DEMO-REQ-401", title="Requirement",
           description="Requirement objective", status="approved")
CASE = dict(type="test_case", id="DEMO-TST-402", title="Definition",
            description="Objective", status="approved", method="manual", level="unit",
            steps=["Carry out the procedure"], expected=["Observe the expected result"],
            relationships=[dict(type="verifies", target=REQ["id"])])
REFS = [{"path": "missing/a b#é.py", "selector": "<opaque>[x]"},
        {"path": "missing/a%41.py"}, {"path": "missing/a b#é.py", "selector": "other"}]


def bundle(version, *records, markdown=False):
    data = yaml.safe_dump(dict(schema_version=version, artifacts=list(records)),
                          allow_unicode=True)
    return "---\n" + data + "---\nBody\n" if markdown else data


def collect(tmp_path, documents):
    for name, content in documents.items():
        (tmp_path / name).write_text(content, encoding="utf-8")
    config = ResolvedConfiguration("Demo", {"key": "demo", "namespaces": ["DEMO"]},
                                   [], 0, [], [])
    run = Evaluation(configuration=config)
    with open_directory(tmp_path) as root:
        graph = collect_graph(root, sorted(documents), run)
    return graph, run.diagnostics


@pytest.mark.parametrize("markdown", [False, True])
@pytest.mark.parametrize("version", ["0.1", "0.2"])
def test_mixed_endpoint_and_reference_normalization(tmp_path, markdown, version):
    other = "0.2" if version == "0.1" else "0.1"
    suffix = "md" if markdown else "yaml"
    case = dict(CASE, implementation_refs=REFS) if other == "0.2" else CASE
    graph, findings = collect(tmp_path, {
        f"req.{suffix}": bundle(version, REQ, markdown=markdown),
        f"test.{suffix}": bundle(other, case, markdown=markdown),
        "empty.yaml": bundle(other),
    })
    assert findings == []
    req, test = graph["artifacts"]
    assert graph["incoming"][REQ["id"]] == [{"source": CASE["id"], "edge_index": 0}]
    assert req["record"]["id"] == REQ["id"]
    assert test["record"] == (dict(case, body="Body\n") if markdown else case)


def test_duplicate_is_shared(tmp_path):
    graph, findings = collect(tmp_path, {"a.yaml": bundle("0.1", REQ),
                                         "b.md": bundle("0.2", REQ, markdown=True)})
    assert graph is None
    assert Counter((d["code"], d["artifact_id"]) for d in findings) == {
        ("DUPLICATE_ID", REQ["id"]): 1
    }


@pytest.mark.parametrize(("name", "document", "code"), [
    ("a.yaml", "schema_version: '9.9'\nextra: true\nartifacts: bad\n", "ARTIFACT_VERSION_UNSUPPORTED"),
    ("a.yaml", "schema_version: '9.9'\n", "ARTIFACT_VERSION_UNSUPPORTED"),
    ("a.yaml", "schema_version: '0.2'\n", "ARTIFACT_SCHEMA_INVALID"),
    ("a.yaml", "schema_version: 9.9\n", "ARTIFACT_SCHEMA_INVALID"),
    ("a.yaml", "schema_version: '9.9'\nschema_version: '0.2'\n", "YAML_INVALID"),
    ("a.md", "---\nschema_version: '9.9'\nartifacts: []\n---\n", "MARKDOWN_INVALID"),
    ("a.md", bundle("9.9", REQ, markdown=True), "ARTIFACT_VERSION_UNSUPPORTED"),
])
def test_precedence(tmp_path, name, document, code):
    graph, findings = collect(tmp_path, {name: document})
    assert graph is None
    assert [(d["code"], d["artifact_id"], d["location"]["path"]) for d in findings] == [
        (code, None, name)
    ]


@pytest.mark.parametrize("path", [
    "/a", "C:/a", "tests//a", "tests/../a", "tests/.GiT/a", "tests/%2fa",
    "tests/%2e%2e/a", "tests/.g%69t/a", "tests/a%25b", "tests/a%00b",
    "tests/a%7fb", "tests/a%c2%85b", "tests/a%5cb", "tests/a\\b",
    "tests/CON", "tests/NUL.txt", "tests/COM1", "tests/a.", "tests/a ",
    "https://example.test/a", "tests/a?b",
])
def test_path_rejection(path):
    assert structural_error(dict(CASE, implementation_refs=[{"path": path}]),
                            {"DEMO"}, "0.2") == "ARTIFACT_SCHEMA_INVALID"


@pytest.mark.parametrize("refs", [
    None, [None], [[]], [{}], [{"path": 4}], [{"path": "a", "framework": "x"}],
    *[[{"path": "a", "selector": selector}]
      for selector in (None, True, "", " ", "a\tb", "a\nb", "a\0b", "a\u2028b")],
])
def test_reference_shape_rejection(refs):
    assert structural_error(dict(CASE, implementation_refs=refs), {"DEMO"},
                            "0.2") == "ARTIFACT_SCHEMA_INVALID"


def test_references_are_versioned_and_test_only():
    assert structural_error(dict(CASE, implementation_refs=[]), {"DEMO"}, "0.2") is None
    assert structural_error(dict(CASE, implementation_refs=[]), {"DEMO"}, "0.1")
    assert structural_error(dict(REQ, implementation_refs=[]), {"DEMO"}, "0.2")


def test_installed_next_id_retains_the_original_contract(project_factory):
    project = project_factory(committed=False, initialize=False)
    (project / "artifacts" / "mixed.yaml").write_text(
        bundle("0.2", dict(CASE, implementation_refs=REFS)), encoding="utf-8"
    )
    command = Path(sysconfig.get_path("scripts")) / "reqspindle"
    proc = subprocess.run([command, "next-id", "--project", project, "--type", "test_case",
                           "--format", "json"], capture_output=True)
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["report_version"] == "0.1"
    assert data["candidate_id"] == "DEMO-TST-403"


def test_missing_installed_schema_is_an_operational_failure(tmp_path):
    import reqspindle

    installed = Path(reqspindle.__file__).parent
    isolated = tmp_path / "reqspindle"
    shutil.copytree(installed, isolated)
    (isolated / "schemas" / "artifacts-0.2.schema.json").unlink()
    result = subprocess.run(
        [sys.executable, "-m", "reqspindle", "validate", "--format", "json"],
        cwd=tmp_path, env={**os.environ, "PYTHONPATH": str(tmp_path)}, capture_output=True,
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr == b"Installed engineering schemas are unavailable.\n"
