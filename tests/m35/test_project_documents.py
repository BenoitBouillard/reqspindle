"""M3.5 project documents: automated oracles for the extended RSP-TST-325-331 steps."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from PIL import Image
import pytest
import yaml

from conftest import ROOT, commit, git
from reqspindle.portal.identity import route_for_artifact, route_for_document

sys.path.insert(0, str(ROOT / "tests" / "m34"))
from test_documents import declaring_items, document_warnings, read_page, run, tree  # noqa: E402

CONFIG_LOCATION = {"source": "minimal", "path": "reqspindle.yaml"}
PROCESS = """# Engineering process

uniqueprocessterm explains the [shared guide](guide.md#setup) and [item](DEMO-UC-001).

![authorized](../images/ok.png) ![unauthorized](../images/no.png)

```mermaid
flowchart LR
  A --> B
```
"""
GUIDE = "# Shared guide\n\nuniquesharedterm\n\n## Setup\n\nSteps.\n"
DECLARED = ["docs/process.md", "docs/guide.md", "./docs/guide.md", "docs/missing.md", "docs/guide.md#setup",
            "../outside.md", ".git/x.md", "docs/big.md", "docs/link.md", "docs/sub/../scope.md"]
EXPECTED = [
    ("DOCUMENT_REFERENCE_INVALID", "docs/missing.md", "missing"),
    ("DOCUMENT_REFERENCE_INVALID", "docs/guide.md#setup", "invalid"),
    ("DOCUMENT_REFERENCE_INVALID", "../outside.md", "outside_source"),
    ("DOCUMENT_REFERENCE_INVALID", ".git/x.md", "unsafe"),
    ("DOCUMENT_REFERENCE_INVALID", "docs/big.md", "limit"),
    ("DOCUMENT_REFERENCE_INVALID", "docs/link.md", "unsafe"),
]
ITEM_EXPECTED = [("DOCUMENT_SECTION_MISSING", "../docs/guide.md#absent", "section_missing")]
SOURCE = {"key": "minimal", "path": ".", "namespaces": ["DEMO"], "include": ["artifacts/*.yaml", "artifacts/*.md"]}


def configuration(documents=None, *, version="0.5", context="standalone", extra=None):
    document = {"config_version": version, "project": "Minimal example", "sources": [SOURCE]}
    if version in ("0.4", "0.5"):
        document["context"] = context
    if version != "0.1":
        document["portal"] = {"resources": {"include": ["images/ok.png"]}}
    if documents is not None:
        document["documents"] = documents
    document.update(extra or {})
    return yaml.safe_dump(document, allow_unicode=True, sort_keys=False)


def items(documents=True):
    record = {"id": "DEMO-UC-001", "type": "use_case", "title": "Check the service", "status": "draft",
              "description": "An operator checks the service."}
    if documents:
        record["documents"] = ["../docs/guide.md#setup", "../docs/guide.md#absent", "../docs/item-only.md"]
    requirement = {"id": "DEMO-REQ-001", "type": "requirement", "title": "Respond", "status": "approved",
                   "description": "The service shall respond.",
                   "relationships": [{"type": "addresses", "target": "DEMO-UC-001"}]}
    return {"schema_version": "0.3" if documents else "0.2", "artifacts": [record, requirement]}


@pytest.fixture
def project(project_factory):
    root = project_factory(committed=False)
    (root / "artifacts/health-check.md").unlink()
    (root / "artifacts/use-cases.yaml").write_text(yaml.safe_dump(items()), encoding="utf-8")
    (root / "reqspindle.yaml").write_text(configuration(DECLARED), encoding="utf-8")
    docs = root / "docs"
    docs.mkdir()
    (docs / "process.md").write_text(PROCESS, encoding="utf-8")
    (docs / "guide.md").write_text(GUIDE, encoding="utf-8")
    (docs / "scope.md").write_text("# System scope\n\nuniquescopeterm\n", encoding="utf-8")
    (docs / "item-only.md").write_text("# Item only\n\nuniqueitemterm\n", encoding="utf-8")
    (docs / "unselected.md").write_text("# Unselected\n\nuniqueunselectedterm\n", encoding="utf-8")
    (docs / "big.md").write_bytes(b"# Big\n" + b"x" * (1024 * 1024))
    (docs / "link.md").symlink_to("guide.md")
    (root / "images").mkdir()
    for name in ("ok.png", "no.png"):
        Image.new("RGB", (4, 3), "navy").save(root / "images" / name)
    commit(root)
    return root


def codes(report):
    return [row["code"] for row in report["diagnostics"]]


# RSP-TST-325 / RSP-TST-326: configuration 0.5 declarations resolve from the root with attributable warnings.
def test_325_326_configuration_declarations(project):
    before = (project / "reqspindle.yaml").read_bytes()
    report = run("validate", project)
    assert (report["report_version"], report["status"], report["integrity"]) == ("0.7", "success", "valid")
    assert sorted(document_warnings(report)) == sorted(EXPECTED + ITEM_EXPECTED)  # restitution order applies
    for row in report["diagnostics"]:
        if row["code"].startswith("DOCUMENT_") and row["document"]["reference"] in dict(
                (reference, reason) for _, reference, reason in EXPECTED):
            assert (row["severity"], row["artifact_id"], row["location"]) == ("warning", None, CONFIG_LOCATION)
    item = [row for row in report["diagnostics"] if row["code"] == "DOCUMENT_SECTION_MISSING"]
    assert [(row["artifact_id"], row["location"]["path"]) for row in item] == [
        ("DEMO-UC-001", "artifacts/use-cases.yaml")]
    policy_warnings = sum(row["violations_by_severity"]["warning"] for row in report["policy_results"])
    assert report["summary"]["warnings"] == len(EXPECTED) + len(ITEM_EXPECTED) + policy_warnings
    assert report["policy_compliance"] in ("compliant", "compliant_with_waivers", "non_compliant")
    records = {entry["record"]["id"]: entry["record"] for entry in report["graph"]["artifacts"]}
    assert records["DEMO-UC-001"]["documents"] == items()["artifacts"][0]["documents"]
    assert (project / "reqspindle.yaml").read_bytes() == before  # inputs are not rewritten
    text = run("validate", project, fmt="text")
    assert b"reqspindle.yaml" in text and b"DOCUMENT_REFERENCE_INVALID" in text
    assert git(project, "status", "--porcelain") == ""


# RSP-TST-325: only owning-source configuration 0.5 admits the list; malformed lists are structural.
def test_325_configuration_versions_and_structure(project):
    config = project / "reqspindle.yaml"
    for version in ("0.1", "0.2", "0.3", "0.4"):
        config.write_text(configuration(["docs/process.md"], version=version))
        assert codes(run("validate", project, code=1)) == ["CONFIG_INVALID"], version
    for value in ("docs/process.md", ["docs/process.md", "docs/process.md"], [""], [" "], [1], [None],
                  ["x" * 1025], {"path": "docs/process.md"}):
        config.write_text(configuration(value))
        rejected = run("validate", project, code=1)
        assert (codes(rejected), rejected["report_version"]) == (["CONFIG_INVALID"], "0.3"), value
    # Without the key, a 0.5 configuration keeps the released artifact-tier contract.
    config.write_text(configuration())
    assert run("validate", project)["report_version"] == "0.5"
    # An explicitly empty list selects the project tier (C5) and declares no reference.
    config.write_text(configuration([]))
    empty = run("validate", project)
    assert empty["report_version"] == "0.7" and document_warnings(empty) == ITEM_EXPECTED
    # No artifact declarations and no documents key: released pre-M3.4 versions.
    (project / "artifacts/use-cases.yaml").write_text(yaml.safe_dump(items(documents=False)))
    config.write_text(configuration())
    assert run("validate", project)["report_version"] == "0.3"
    config.write_text(configuration(["docs/process.md"]))
    only = run("validate", project)
    assert only["report_version"] == "0.7" and document_warnings(only) == []
    policies = subprocess.run([sys.executable, "-m", "reqspindle", "policies", "--project", str(project),
                               "--format", "json"], capture_output=True, check=True)
    assert json.loads(policies.stdout)["policies_version"] == "0.2"


# RSP-TST-326: invariance against a no-document fixture; fixed, non-configurable, non-waivable codes.
def test_326_invariance_and_classification(project, project_factory):
    report = run("validate", project)
    plain = project_factory(name="plain", committed=False)
    (plain / "artifacts/health-check.md").unlink()
    (plain / "artifacts/use-cases.yaml").write_text(yaml.safe_dump(items(documents=False)))
    (plain / "reqspindle.yaml").write_text(configuration())
    commit(plain)
    control = run("validate", plain)
    assert control["report_version"] == "0.3"
    assert [row for row in report["diagnostics"] if not row["code"].startswith("DOCUMENT_")] == control["diagnostics"]

    def strip(graph):
        return [{**entry, "record": {key: value for key, value in entry["record"].items() if key != "documents"}}
                for entry in graph["artifacts"]], graph["incoming"]

    assert strip(report["graph"]) == strip(control["graph"])
    for key in ("coverage", "coverage_policy", "policy_results", "policy_compliance"):
        assert report[key] == control[key], key
    for matrix in ("requirement-to-test", "requirement-to-allocation"):
        assert run("traceability", project, "--matrix", matrix)["requirements"] == run(
            "traceability", plain, "--matrix", matrix)["requirements"]
    config = project / "reqspindle.yaml"
    for extra in ({"policies": {"DOCUMENT_REFERENCE_INVALID": {"severity": "error"}}},
                  {"waivers": [{"rule": "DOCUMENT_REFERENCE_INVALID", "artifact": "DEMO-UC-001", "rationale": "x"}]}):
        config.write_text(configuration(DECLARED, extra=extra))
        assert codes(run("validate", project, code=1)) == ["CONFIG_INVALID"]
    for extra in ({"policies": {"REQUIREMENT_WITHOUT_ORIGIN": {"severity": "error"}}},
                  {"waivers": [{"rule": "USE_CASE_WITHOUT_ACTOR", "artifact": "DEMO-UC-001", "rationale": "x"}]}):
        config.write_text(configuration(DECLARED, extra=extra))  # same shape is valid for ordinary rules
        accepted = subprocess.run([sys.executable, "-m", "reqspindle", "validate", "--project", str(project),
                                   "--format", "json"], capture_output=True)
        assert "CONFIG_INVALID" not in codes(json.loads(accepted.stdout))
    config.write_text(configuration(DECLARED))
    if os.geteuid() == 0:
        pytest.skip("Permission-based unreadability is not observable as root")
    process = project / "docs/process.md"
    process.chmod(0)
    try:
        failed = run("validate", project, code=2)
    finally:
        process.chmod(0o644)
    assert codes(failed).count("INPUT_UNREADABLE") == 1


# RSP-TST-330 / RSP-REQ-346: one shared budget and identity across both mechanisms, in C3 order.
def test_330_shared_budgets(tmp_path, monkeypatch):
    from contextlib import ExitStack

    from reqspindle import documents
    from reqspindle.evaluation import Evaluation
    from reqspindle.filesystem import open_directory

    (tmp_path / "docs").mkdir()
    for name in ("a", "b", "c"):
        (tmp_path / "docs" / f"{name}.md").write_text(f"# {name}\n" + "x" * 54)  # 60 bytes each
    graph = {"artifacts": [{"location": {"source": "s", "path": "records/items.yaml"}, "record": {
        "id": "S-REQ-001", "documents": ["../docs/a.md", "../docs/b.md", "../docs/c.md"]}}]}

    def evaluate(total, count):
        monkeypatch.setattr(documents, "TOTAL_LIMIT", total)
        monkeypatch.setattr(documents, "COUNT_LIMIT", count)
        run = Evaluation()
        with ExitStack() as stack:
            root = stack.enter_context(open_directory(tmp_path))
            facts = documents.evaluate_documents(run, graph, {"s": root}, declarations={"s": ("docs/a.md", "docs/c.md")})
        return facts, [(row["reference"], row["state"], row["reason"]) for row in facts.references]

    facts, rows = evaluate(130, 1000)
    assert sorted(facts.files) == [("s", "docs/a.md"), ("s", "docs/c.md")]
    assert rows == [("docs/a.md", "resolved", None), ("docs/c.md", "resolved", None),
                    ("../docs/a.md", "resolved", None), ("../docs/b.md", "target_unavailable", "limit"),
                    ("../docs/c.md", "resolved", None)]
    facts, rows = evaluate(10_000, 2)
    assert [state for _, state, _ in rows] == ["resolved", "resolved", "resolved", "target_unavailable", "resolved"]
    assert documents.normalized(facts)["project"] == [{"source": "s", "references": ["docs/a.md", "docs/c.md"]}]


# RSP-TST-327 / 329 / 330: overview section, catalogue, document pages, search rows, rendering.
def test_327_329_330_portal(project, tmp_path):
    out = tmp_path / "portal"
    result = run("build", project, "--output-dir", str(out))
    assert (result["build_version"], result["generation"]["status"]) == ("0.6", "verified")
    route = {name: route_for_document("minimal", f"docs/{name}.md")
             for name in ("process", "guide", "scope", "item-only", "unselected", "big")}
    assert not (out / route["unselected"]).exists() and not (out / route["big"]).exists()
    overview = (out / "index.html").read_text()
    section = overview.split('<h2 id="project-documents-heading">', 1)[1].split("</section>", 1)[0]
    entries = re.findall(r"<li>(.*?)</li>", section, re.S)
    assert [Path(href).name for entry in entries for href in re.findall(r'href="([^"]+\.html)"', entry)] == [
        Path(route[name]).name for name in ("process", "guide", "scope")]  # deduplicated, declared order
    assert "Engineering process" in entries[0] and "<code>docs/process.md</code>" in entries[0]
    unavailable = [entry for entry in entries if "unavailable-document" in entry]
    assert len(unavailable) == len(EXPECTED) and all(".html" not in entry for entry in unavailable)
    assert "<code>docs/missing.md</code> (unavailable: missing)" in section
    assert route["item-only"] not in section and "<h3" not in section  # standalone: no source grouping
    for name in ("index.html", "tree.html"):
        listed = (out / "documents" / name).read_text()
        for key in ("process", "guide", "scope", "item-only"):
            assert listed.count(Path(route[key]).name) == 1, (name, key)
        assert Path(route["unselected"]).name not in listed
    listed = (out / "documents/index.html").read_text()
    assert 'class="document-source"' not in listed
    assert re.findall(r'<li><h2><a class="icon-label" href="([^"]+)"', listed) == [
        Path(route[name]).name for name in ("process", "guide", "scope", "item-only")]

    process = (out / route["process"]).read_text()
    assert '<span class="project-document">Project document</span>' in process
    assert 'id="project-selection"' in process and "<code>reqspindle.yaml</code>" in process
    assert "No declaring items." in process
    assert f'href="{Path(route["guide"]).name}#h-setup"' in process
    assert f'href="../{route_for_artifact("DEMO-UC-001")}"' in process
    assert re.search(r'<img loading="lazy" src="\.\./media/[0-9a-f]{64}\.png" alt="authorized">', process)
    assert "unauthorized (Image omitted" in process and 'class="mermaid-diagram"' in process
    guide = (out / route["guide"]).read_text()
    assert 'id="project-selection"' in guide
    rows = declaring_items(guide)
    assert len(rows) == 2 and 'href="#h-setup"' in rows[0]
    assert rows[1].endswith('<span class="unavailable-document">Section unavailable: #absent (section missing)</span>')
    item_only = (out / route["item-only"]).read_text()
    assert "project-selection" not in item_only and "Project document" not in item_only
    detail = (out / route_for_artifact("DEMO-UC-001")).read_text()
    assert "reqspindle.yaml" not in detail  # no fabricated association on the item page

    portal = json.loads((out / "portal.json").read_text())
    assert portal["schema_version"] == "0.6"
    shards = [json.loads(path.read_text()) for path in (out / "data").rglob("*.json")]
    documents = [row for shard in shards if shard.get("kind") == "document" for row in shard["documents"]]
    assert sorted(row["path"] for row in documents) == ["docs/guide.md", "docs/item-only.md", "docs/process.md",
                                                        "docs/scope.md"]
    assert any("uniqueprocessterm" in row["text"] for row in documents)
    output = b"".join(tree(out).values())
    assert b"uniqueunselectedterm" not in output
    diagnostics = [row["record"] for shard in shards if shard.get("kind") == "diagnostic" for row in shard["records"]]
    assert any(row["artifact_id"] is None and row["location"] == CONFIG_LOCATION for row in diagnostics)


# RSP-TST-327: the overview section is absent without project references; artifact-only is never listed.
def test_327_overview_absent(project, tmp_path):
    config = project / "reqspindle.yaml"
    for index, value in enumerate(([], None)):
        config.write_text(configuration(value))
        commit(project)
        out = tmp_path / f"portal-{index}"
        result = run("build", project, "--output-dir", str(out))
        assert result["build_version"] == ("0.6" if value is not None else "0.4")
        overview = (out / "index.html").read_text()
        assert "project-documents-heading" not in overview
        page = (out / route_for_document("minimal", "docs/guide.md")).read_text()
        assert "project-selection" not in page and len(declaring_items(page)) == 2


# RSP-TST-331: deterministic output, proof binding and committed-content gates for project documents.
def test_331_provenance_and_publication(project, tmp_path):
    first, second = tmp_path / "a", tmp_path / "b"
    one = run("build", project, "--output-dir", str(first))
    two = run("build", project, "--output-dir", str(second))
    assert one == two and tree(first) == tree(second)
    assert str(project).encode() not in b"".join(tree(first).values())
    manifest = json.loads((first / "manifest.json").read_text())
    proof = json.loads((first / "generation.json").read_text())
    assert (manifest["manifest_version"], proof["domain"]) == ("0.3", "reqspindle-generation-v6")
    assert proof["input"]["documents"]["project"] == [{"source": "minimal", "references": DECLARED}]
    raw = (project / "docs/process.md").read_bytes()
    assert {"source": "minimal", "path": "docs/process.md", "size": len(raw), "sha256": sha256(raw).hexdigest(),
            "provenance": "committed_match"} in manifest["documents"]
    assert [row["path"] for row in manifest["documents"]].count("docs/guide.md") == 1
    assert manifest["documents"] == proof["input"]["documents"]["files"]
    assert one["publication"]["eligible"] is True

    (project / "docs/process.md").write_text(PROCESS + "\nchanged\n", encoding="utf-8")
    dirty = run("build", project, "--output-dir", str(tmp_path / "c"), "--allow-dirty")
    assert "DOCUMENT_NOT_COMMITTED" in dirty["publication"]["reasons"] and not dirty["publication"]["eligible"]
    assert "Not established as committed" in (tmp_path / "c" / route_for_document("minimal", "docs/process.md")).read_text()
    git(project, "checkout", "--", "docs/process.md")
    (project / "docs/new.md").write_text("# New\n", encoding="utf-8")
    (project / "reqspindle.yaml").write_text(configuration([*DECLARED, "docs/new.md"]))
    git(project, "add", "reqspindle.yaml")
    git(project, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
        "commit", "-qm", "Declare an untracked project document")
    untracked = run("build", project, "--output-dir", str(tmp_path / "d"), "--allow-dirty")
    files = json.loads((tmp_path / "d/manifest.json").read_text())["documents"]
    assert {row["path"]: row["provenance"] for row in files}["docs/new.md"] == "unknown"
    assert "DOCUMENT_NOT_COMMITTED" in untracked["publication"]["reasons"]
    gated = run("build", project, "--output-dir", str(tmp_path / "e"), "--allow-dirty",
                "--require-publishable", code=1)
    assert gated["status"] == "gate_rejected"


IMAGES = "\n![authorized](../images/ok.png) ![unauthorized](../images/no.png)\n"


def source(tmp_path, project_factory, key, config_version, documents=None, item_documents=None, *,
           artifacts=True, resources=None):
    root = project_factory(name=key, committed=False)
    shutil.rmtree(root / "artifacts")
    (root / "records").mkdir()
    (root / "docs").mkdir()
    (root / "docs/guide.md").write_text(f"# {key.capitalize()} guide\n\nfederatedterm{key}\n{IMAGES}")
    (root / "docs/shared.md").write_text(f"# {key.capitalize()} shared\n")
    (root / "images").mkdir()
    for name in ("ok.png", "no.png"):
        Image.new("RGB", (4, 3), "teal").save(root / "images" / name)
    record = {"id": f"{key.upper()}-REQ-001", "type": "requirement", "title": key, "status": "draft",
              "description": "Fixture."}
    if item_documents is not None:
        record["documents"] = item_documents
    if artifacts:
        (root / "records/items.yaml").write_text(yaml.safe_dump(
            {"schema_version": "0.3" if item_documents is not None else "0.2", "artifacts": [record]}))
    else:
        (root / "records/.keep").write_text("")
    config = {"config_version": config_version, "context": "federated-source", "project": key,
              "sources": [{"key": key, "path": ".", "namespaces": [key.upper()], "include": ["records/*.yaml"]}]}
    if documents is not None:
        config["documents"] = documents
    if resources is not None:
        config["portal"] = {"resources": {"include": resources}}
    (root / "reqspindle.yaml").write_text(yaml.safe_dump(config))
    commit(root)
    return root


# RSP-TST-325 / 327 / 331: mixed 0.4/0.5 sources, per-source identities, grouping and federated successors.
def test_325_327_331_federation(project_factory, tmp_path):
    source(tmp_path, project_factory, "first", "0.5", documents=["docs/guide.md", "docs/absent.md"])
    source(tmp_path, project_factory, "second", "0.4", item_documents=["../docs/guide.md"])
    third_root = source(tmp_path, project_factory, "third", "0.5", documents=["docs/shared.md", "docs/guide.md"],
                        item_documents=["../docs/z/item.md", "../docs/guide.md", "../docs/a/item.md"])
    for folder in ("z", "a"):
        (third_root / "docs" / folder).mkdir()
        (third_root / "docs" / folder / "item.md").write_text("# A matching title\n")
    commit(third_root)
    integration = tmp_path / "integration"
    integration.mkdir()
    sources = {"third": "../third", "first": "../first", "second": "../second"}
    for version in ("0.4", "0.5"):
        (integration / "reqspindle.yaml").write_text(yaml.safe_dump({
            "config_version": version, "context": "federated-project", "project": "Federated", "sources": sources},
            sort_keys=False))
        report = run("validate", integration)
        assert report["report_version"] == "0.8", version
        assert document_warnings(report) == [("DOCUMENT_REFERENCE_INVALID", "docs/absent.md", "missing")]
        [warning] = [row for row in report["diagnostics"] if row["code"].startswith("DOCUMENT_")]
        assert (warning["artifact_id"], warning["location"]) == (None, {"source": "first", "path": "reqspindle.yaml"})
    result = run("build", integration, "--output-dir", str(tmp_path / "portal"))
    assert (result["build_version"], result["generation"]["status"]) == ("0.7", "verified")
    out = tmp_path / "portal"
    manifest = json.loads((out / "manifest.json").read_text())
    proof = json.loads((out / "generation.json").read_text())
    assert (manifest["manifest_version"], proof["domain"]) == ("0.4", "reqspindle-generation-v9")
    assert json.loads((out / "portal.json").read_text())["schema_version"] == "0.7"
    assert [(row["source"], row["path"], row["provenance"]) for row in manifest["documents"]] == [
        ("first", "docs/guide.md", "committed_match"), ("second", "docs/guide.md", "committed_match"),
        ("third", "docs/a/item.md", "committed_match"), ("third", "docs/guide.md", "committed_match"),
        ("third", "docs/shared.md", "committed_match"), ("third", "docs/z/item.md", "committed_match")]
    assert proof["input"]["documents"]["source_order"] == ["third", "first", "second"]
    listed = (out / "documents/index.html").read_text()
    assert re.findall(r'<h2 id="document-source-([a-z]+)">', listed) == ["third", "first", "second"]
    third_list = listed.split('id="document-source-third">', 1)[1].split("</section>", 1)[0]
    assert re.findall(r"<code>(docs/[^<]+)</code>", third_list) == [
        "docs/shared.md", "docs/guide.md", "docs/a/item.md", "docs/z/item.md"]
    assert proof["input"]["documents"]["project"] == [
        {"source": "first", "references": ["docs/guide.md", "docs/absent.md"]},
        {"source": "third", "references": ["docs/shared.md", "docs/guide.md"]}]
    overview = (out / "index.html").read_text()
    section = overview.split('<h2 id="project-documents-heading">', 1)[1].split("</section>", 1)[0]
    assert re.findall(r'<h3 id="project-source-([a-z-]+)">', section) == ["first", "third"]
    first, third = section.split('<h3 id="project-source-third">')
    assert Path(route_for_document("first", "docs/guide.md")).name in first
    assert "<code>docs/absent.md</code> (unavailable: missing)" in first
    assert [Path(route_for_document("third", name)).name in third for name in ("docs/shared.md", "docs/guide.md")] == [True, True]
    assert route_for_document("second", "docs/guide.md") not in section
    second_page = (out / route_for_document("second", "docs/guide.md")).read_text()
    assert "project-selection" not in second_page
    third_page = (out / route_for_document("third", "docs/guide.md")).read_text()
    assert "of source third" in third_page and len(declaring_items(third_page)) == 1
    local = run("validate", tmp_path / "first")
    assert local["report_version"] == "0.8"

    # A document-only source keyed "heading" (no overview ID collision), source-specific raster authorization
    # and committed provenance (design C9).
    source(tmp_path, project_factory, "heading", "0.5", documents=["docs/guide.md"], artifacts=False,
           resources=["images/ok.png"])
    (integration / "reqspindle.yaml").write_text(yaml.safe_dump({
        "config_version": "0.5", "context": "federated-project", "project": "Federated",
        "sources": dict(sources, heading="../heading")}, sort_keys=False))
    report = run("validate", integration)
    assert ("heading", "complete") in [(row["key"], row["outcome"]) for row in report["sources"]]
    assert not [row for row in report["graph"]["artifacts"] if row["location"]["source"] == "heading"]
    out = tmp_path / "portal-heading"
    result = run("build", integration, "--output-dir", str(out), "--require-publishable")
    assert (result["build_version"], result["publication"]["eligible"]) == ("0.7", True)
    # CLI references for the traceability export parity checked by frontend/test/m35-smoke.mjs.
    trace = run("traceability", integration, "--source", "first")
    assert [row["source"] for row in trace["requirements"]] == ["first"]
    (tmp_path / "traceability-first.json").write_text(json.dumps(trace), encoding="utf-8")
    (tmp_path / "traceability-first.csv").write_bytes(run("traceability", integration, "--source", "first", fmt="csv"))
    manifest = json.loads((out / "manifest.json").read_text())
    raw = (tmp_path / "heading/docs/guide.md").read_bytes()
    assert {"source": "heading", "path": "docs/guide.md", "size": len(raw), "sha256": sha256(raw).hexdigest(),
            "provenance": "committed_match"} in manifest["documents"]
    authorized = r'<img loading="lazy" src="\.\./media/[0-9a-f]{64}\.png" alt="authorized">'
    heading_page = (out / route_for_document("heading", "docs/guide.md")).read_text()
    assert re.search(authorized, heading_page) and "unauthorized (Image omitted" in heading_page
    first_page = (out / route_for_document("first", "docs/guide.md")).read_text()
    assert not re.search(authorized, first_page) and first_page.count("(Image omitted") == 2
    assert [(row["source"], row["path"]) for row in manifest["resources"]] == [("heading", "images/ok.png")]
    overview = (out / "index.html").read_text()
    ids = re.findall(r' id="([^"]+)"', overview)
    assert len(ids) == len(set(ids)) and ids.count("project-documents-heading") == 1
    section = overview.split('<h2 id="project-documents-heading">', 1)[1].split("</section>", 1)[0]
    assert re.findall(r'<h3 id="project-source-([a-z-]+)">', section) == ["first", "heading", "third"]
    assert re.findall(r'<ul [^>]*aria-labelledby="([^"]+)"', section) == [
        "project-source-first", "project-source-heading", "project-source-third"]
    (tmp_path / "heading/docs/guide.md").write_text(raw.decode() + "\nchanged\n")
    dirty = run("build", integration, "--output-dir", str(tmp_path / "portal-dirty"), "--allow-dirty")
    assert "DOCUMENT_NOT_COMMITTED" in dirty["publication"]["reasons"] and not dirty["publication"]["eligible"]
    files = json.loads((tmp_path / "portal-dirty/manifest.json").read_text())["documents"]
    assert {(row["source"], row["path"]): row["provenance"] for row in files}[("heading", "docs/guide.md")] == "unknown"
    gated = run("build", integration, "--output-dir", str(tmp_path / "portal-gated"), "--allow-dirty",
                "--require-publishable", code=1)
    assert gated["status"] == "gate_rejected"
    (integration / "reqspindle.yaml").write_text(yaml.safe_dump({
        "config_version": "0.5", "context": "federated-project", "project": "Federated", "sources": sources}))
    legacy = tmp_path / "second/reqspindle.yaml"
    legacy.write_text(legacy.read_text().replace("config_version: '0.4'", "config_version: '0.3'")
                      .replace("context: federated-source\n", ""))
    commit(tmp_path / "second")
    rejected = run("validate", integration, code=1)
    assert ("CONFIG_INVALID", "second") in [(row["code"], (row["location"] or {}).get("source"))
                                            for row in rejected["diagnostics"]]
    forbidden = yaml.safe_load((integration / "reqspindle.yaml").read_text())
    (integration / "reqspindle.yaml").write_text(yaml.safe_dump(dict(forbidden, documents=["docs/guide.md"])))
    assert codes(run("validate", integration, code=1)) == ["CONFIG_INVALID"]


# RSP-TST-284 / RSP-TST-286: effective catalogue order is bound separately from engineering facts.
@pytest.mark.parametrize(("project_documents", "domain"), [(None, 8), (["docs/guide.md"], 9)])
def test_284_federated_catalogue_order(project_factory, tmp_path, project_documents, domain):
    from reqspindle.portal.identity import validate_proof

    source(tmp_path, project_factory, "first", "0.5", documents=project_documents,
           item_documents=["../docs/guide.md"])
    source(tmp_path, project_factory, "second", "0.4", item_documents=["../docs/guide.md"])
    source(tmp_path, project_factory, "third", "0.4")
    integration = tmp_path / "integration"
    integration.mkdir()
    out = tmp_path / "portal"

    def generate(order):
        config = {"config_version": "0.5", "context": "federated-project", "project": "Federated",
                  "sources": {key: f"../{key}" for key in order}}
        (integration / "reqspindle.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
        built = run("build", integration, "--output-dir", str(out), "--require-publishable")
        proof = json.loads((out / "generation.json").read_text())
        assert proof["domain"] == f"reqspindle-generation-v{domain}"
        return built, proof

    before, original = generate(("second", "third", "first"))
    assert original["input"]["documents"]["source_order"] == ["second", "first"]
    before_tree = tree(out)
    report = run("validate", integration)
    matrices = {kind: run("traceability", integration, "--matrix", kind)
                for kind in ("requirement-to-test", "source-verification")}
    irrelevant, equivalent = generate(("second", "first", "third"))
    assert irrelevant["federation_config_sha256"] != before["federation_config_sha256"]
    assert irrelevant["generation"] == before["generation"]
    assert equivalent == original and tree(out) == before_tree

    after, reordered = generate(("first", "second", "third"))
    assert after["generation"]["content_fingerprint"] != before["generation"]["content_fingerprint"]
    assert json.loads((out / "manifest.json").read_text())["generation_id"] != json.loads(
        before_tree["manifest.json"])["generation_id"]
    assert original["input"]["documents"].pop("source_order") == ["second", "first"]
    assert reordered["input"]["documents"].pop("source_order") == ["first", "second"]
    assert reordered == original
    assert run("validate", integration) == report
    for kind, expected in matrices.items():
        assert run("traceability", integration, "--matrix", kind) == expected

    listed = (out / "documents/index.html").read_text()
    assert re.findall(r'<h2 id="document-source-([a-z]+)">', listed) == ["first", "second"]
    listed_tree = (out / "documents/tree.html").read_text().split('<div class="document-tree">', 1)[1]
    assert listed_tree.index("<span>first</span>") < listed_tree.index("<span>second</span>")
    assert "<span>third</span>" not in listed_tree
    reordered["input"]["documents"]["source_order"] = ["first", "third"]
    with pytest.raises(ValueError, match="document-bearing sources"):
        validate_proof(reordered)


# RSP-TST-332 (automated part): the installed guide's project-document example works without an item.
def test_332_guide_example(project_factory, tmp_path):
    from importlib.resources import files

    guide = files("reqspindle").joinpath("guides", "engineering-guide.md").read_text(encoding="utf-8")
    section = guide.split("## Project documents", 1)[1].split("\n## ", 1)[0]
    example = yaml.safe_load(section.split("```yaml\n", 1)[1].split("```", 1)[0])
    project = project_factory(committed=False)
    (project / "artifacts/health-check.md").unlink()
    (project / "reqspindle.yaml").write_text(yaml.safe_dump(example))
    (project / "docs").mkdir()
    for name in example["documents"]:
        (project / name).write_text(f"# {Path(name).stem.replace('-', ' ').capitalize()}\n")
    commit(project)
    report = run("validate", project)
    assert report["report_version"] == "0.7" and document_warnings(report) == []
    assert all("documents" not in entry["record"] for entry in report["graph"]["artifacts"])
    out = tmp_path / "portal"
    run("build", project, "--output-dir", str(out))
    overview = (out / "index.html").read_text()
    for name in example["documents"]:
        assert Path(route_for_document("demo", name)).name in overview
    for token in ('config_version: "0.5"', "federated-source", "federated-project", "CONFIG_INVALID",
                  "DOCUMENT_REFERENCE_INVALID", "artifact_id: null", "#fragment", "1 MiB", "report 0.7",
                  "DOCUMENT_NOT_COMMITTED", "portal.resources.include", "no migration"):
        assert token in section, token


# RSP-TST-331: the official federated publication verifier accepts the project tier and keeps its gates.
def test_331_federated_publication_gate(project_factory, tmp_path):
    from contextlib import ExitStack

    from reqspindle import filesystem as fs
    from reqspindle.portal.publication import AcceptedBaseline, PublicationAuthorization, verify_federated_publication

    source(tmp_path, project_factory, "first", "0.5", documents=["docs/guide.md"])
    source(tmp_path, project_factory, "second", "0.4", item_documents=["../docs/guide.md"])
    integration = tmp_path / "integration"
    integration.mkdir()
    (integration / "reqspindle.yaml").write_text(yaml.safe_dump({
        "config_version": "0.5", "context": "federated-project", "project": "Federated",
        "sources": {"first": "../first", "second": "../second"}}))
    out = tmp_path / "stage"
    result = run("build", integration, "--output-dir", str(out), "--require-publishable")
    assert (result["build_version"], result["publication"]["eligible"]) == ("0.7", True)
    manifest = json.loads((out / "manifest.json").read_bytes())
    acceptance = AcceptedBaseline(manifest["generation_id"], result["generation"]["manifest_digest"])
    authorization = PublicationAuthorization(
        acceptance, result["federation_config_sha256"], result["tool_version"],
        tuple((row["key"], row["commit"], row["branch"], row["workspace"]) for row in result["sources"]),
        (), "test audience", "test destination")
    with ExitStack() as stack:
        stage, config = fs.anchor_directory(out, stack), fs.anchor_directory(integration, stack)
        verify_federated_publication(stage, config, result, acceptance, authorization,
                                     audience="test audience", destination="test destination")
        with pytest.raises(ValueError, match="federated proof"):
            verify_federated_publication(stage, config, dict(result, build_version="0.5"), acceptance, authorization,
                                         audience="test audience", destination="test destination")
