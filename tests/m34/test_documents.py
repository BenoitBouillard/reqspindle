"""M3.4 engineering documents: RSP-TST-325-331 automated oracles and the TST-232 extension."""

from hashlib import sha256
from html.parser import HTMLParser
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
from reqspindle.graph import structural_error
from reqspindle.portal.identity import route_for_artifact, route_for_document

sys.path.insert(0, str(ROOT / "tests" / "m4"))
from test_authoring import CASE, REFS, REQ, bundle, collect  # noqa: E402

GUIDE = """# Guide Title

Intro [setup](#setup), [other](sub/other.md#details), [item](DEMO-UC-001), [bare] DEMO-UC-001,
[missing](#nope), [unselected](unselected.md), [external](https://example.org/x) and
[artifact file](../artifacts/decision.md).

![authorized](../images/ok.png) ![unauthorized](../images/no.png)

<script>alert(1)</script>

## Café

| a | b |
| - | - |
| 1 | 2 |

## Setup

```mermaid
flowchart LR
  A --> B
```

```mermaid
flowchart LR
  A -->
```

```python
print("code")
```

## Setup
"""
OTHER = "Other has no heading.\n\n## Details\n\nBack to [guide](../guide.md#caf%C3%A9).\n"
UNSELECTED = "# Unselected\n\nuniqueunselectedterm\n"
REFERENCES = [
    "../docs/guide.md", "../docs/./sub/../guide.md#caf%C3%A9", "../docs/guide.md#café",
    "../docs/guide.md#setup-1", "../docs/sub/other.md#details", "../docs/guide.md#nope",
    "../docs/missing.md", "../../outside.md", "../.git/x.md", "/etc/x.md", "https://example.org/x.md",
    "../docs/guide.txt", "../docs/bom.md", "../docs/latin.md", "../docs/large.md", "../docs/link.md",
    "../docs/edge.md", "../docs/section-only.md#absent",
]
EXPECTED = [
    ("DOCUMENT_REFERENCE_INVALID", "../docs/missing.md", "missing"),
    ("DOCUMENT_REFERENCE_INVALID", "../../outside.md", "outside_source"),
    ("DOCUMENT_REFERENCE_INVALID", "../.git/x.md", "unsafe"),
    ("DOCUMENT_REFERENCE_INVALID", "/etc/x.md", "invalid"),
    ("DOCUMENT_REFERENCE_INVALID", "https://example.org/x.md", "invalid"),
    ("DOCUMENT_REFERENCE_INVALID", "../docs/guide.txt", "invalid"),
    ("DOCUMENT_REFERENCE_INVALID", "../docs/bom.md", "encoding"),
    ("DOCUMENT_REFERENCE_INVALID", "../docs/latin.md", "encoding"),
    ("DOCUMENT_REFERENCE_INVALID", "../docs/large.md", "limit"),
    ("DOCUMENT_REFERENCE_INVALID", "../docs/link.md", "unsafe"),
    ("DOCUMENT_SECTION_MISSING", "../docs/guide.md#nope", "section_missing"),
    ("DOCUMENT_SECTION_MISSING", "../docs/section-only.md#absent", "section_missing"),
]


def run(command, project, *args, code=0, fmt="json"):
    result = subprocess.run([sys.executable, "-m", "reqspindle", command, "--project", str(project),
                             "--format", fmt, *args], cwd=Path(project).parent, capture_output=True)
    assert result.returncode == code, (result.stdout[-4000:], result.stderr[-4000:])
    assert result.stderr == b""
    return json.loads(result.stdout) if fmt == "json" else result.stdout


def items(references):
    return [
        {"id": "DEMO-UC-001", "type": "use_case", "title": "Check the service", "status": "draft",
         "description": "An operator checks the service.", "documents": references},
        {"id": "DEMO-REQ-001", "type": "requirement", "title": "Respond", "status": "approved",
         "description": "The service shall respond.", "documents": ["../docs/sub/other.md", "../docs/notes.md"],
         "relationships": [{"type": "addresses", "target": "DEMO-UC-001"}],
         "body": "See [guide](../docs/guide.md#setup) and [unselected](../docs/unselected.md)."},
    ]


@pytest.fixture
def documented(project_factory):
    project = project_factory(committed=False)
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text().replace('"0.1"', '"0.3"')
                      + 'portal:\n  resources:\n    include: ["images/ok.png"]\n')
    (project / "artifacts/health-check.md").unlink()
    (project / "artifacts/use-cases.yaml").write_text(yaml.safe_dump(
        {"schema_version": "0.3", "artifacts": items(REFERENCES)}, allow_unicode=True), encoding="utf-8")
    decision = {"id": "DEMO-ADR-001", "type": "decision", "title": "Front matter", "status": "draft",
                "description": "Decision record.", "disposition": "proposed",
                "documents": ["../docs/guide.md#setup"],
                "relationships": [{"type": "documents", "target": "DEMO-REQ-001"}]}
    (project / "artifacts/decision.md").write_text(bundle("0.3", decision, markdown=True), encoding="utf-8")
    docs = project / "docs"
    (docs / "sub").mkdir(parents=True)
    (docs / "guide.md").write_text(GUIDE, encoding="utf-8")
    (docs / "sub/other.md").write_text(OTHER, encoding="utf-8")
    (docs / "unselected.md").write_text(UNSELECTED, encoding="utf-8")
    (docs / "section-only.md").write_text("# Section only\n\n## Present\n", encoding="utf-8")
    (docs / "notes.md").write_text("Plain notes without headings.\n", encoding="utf-8")
    (docs / "guide.txt").write_text("# Text\n", encoding="utf-8")
    (docs / "bom.md").write_bytes(b"\xef\xbb\xbf# Bom\n")
    (docs / "latin.md").write_bytes(b"# Caf\xe9\n")
    (docs / "large.md").write_bytes(b"# Large\n" + b"x" * (1024 * 1024 - 7))
    (docs / "edge.md").write_bytes(b"# Edge\n" + b"x" * (1024 * 1024 - 7))
    (docs / "link.md").symlink_to("guide.md")
    (project / "images").mkdir()
    for name in ("ok.png", "no.png"):
        Image.new("RGB", (4, 3), "navy").save(project / "images" / name)
    commit(project)
    return project


def document_warnings(report):
    return [(row["code"], row["document"]["reference"], row["document"]["reason"])
            for row in report["diagnostics"] if row["code"].startswith("DOCUMENT_")]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids, self.classes, self.text = [], set(), [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if attrs.get("class"):
            self.classes.append(attrs["class"])

    def handle_data(self, data):
        self.text.append(data)


def read_page(root, route):
    return Page((root / route).read_text(encoding="utf-8"))


def tree(root):
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*")) if path.is_file()}


# RSP-TST-325 / amended RSP-TST-232: versions coexist; legacy contracts unchanged.
def test_325_232_mixed_versions_and_legacy_contracts(tmp_path):
    documented_case = dict(CASE, id="DEMO-TST-403", implementation_refs=REFS, documents=["a.md", "b.md#x"])
    graph, findings = collect(tmp_path, {
        "a.yaml": bundle("0.1", REQ), "b.md": bundle("0.2", dict(CASE, implementation_refs=REFS), markdown=True),
        "c.yaml": bundle("0.3", documented_case), "d.md": bundle("0.3", dict(REQ, id="DEMO-REQ-404"), markdown=True),
    })
    assert findings == []
    records = {entry["record"]["id"]: entry["record"] for entry in graph["artifacts"]}
    assert records["DEMO-TST-403"] == documented_case
    assert [ref["source"] for ref in graph["incoming"][REQ["id"]]] == ["DEMO-TST-402", "DEMO-TST-403"]
    for version in ("0.1", "0.2"):
        assert structural_error(dict(REQ, documents=["a.md"]), {"DEMO"}, version) == "ARTIFACT_SCHEMA_INVALID"
    assert structural_error(dict(CASE, implementation_refs=[]), {"DEMO"}, "0.1") == "ARTIFACT_SCHEMA_INVALID"
    assert structural_error(documented_case, {"DEMO"}, "0.3") is None
    assert structural_error(dict(REQ, documents=[]), {"DEMO"}, "0.3") is None
    for value in ("a.md", ["a.md", "a.md"], [""], [" "], [1], ["x" * 1025], [None]):
        assert structural_error(dict(REQ, documents=value), {"DEMO"}, "0.3") == "ARTIFACT_SCHEMA_INVALID"
    catalogue = yaml.safe_load((ROOT / "examples/all-types/artifacts/catalogue.yaml").read_text())
    for record in catalogue["artifacts"]:
        assert structural_error(dict(record, documents=["x.md"]), {"ALL"}, "0.3") is None, record["type"]
    for name in ("artifacts-0.1", "artifacts-0.2"):
        path = f"schemas/{name}.schema.json"
        assert (ROOT / path).read_bytes() == subprocess.check_output(
            ["git", "-C", str(ROOT), "show", f"7103233809e23cc6a9d0db41079796acc75ebc37:{path}"])


# RSP-TST-325 / RSP-TST-326: confined resolution and fixed-severity attributable warnings.
def test_325_326_validate_resolution_and_warnings(documented):
    report = run("validate", documented)
    assert (report["report_version"], report["status"], report["integrity"]) == ("0.5", "success", "valid")
    assert sorted(document_warnings(report)) == sorted(EXPECTED)
    policy_warnings = sum(row["violations_by_severity"]["warning"] for row in report["policy_results"])
    assert report["summary"]["warnings"] == len(EXPECTED) + policy_warnings
    for row in (row for row in report["diagnostics"] if row["code"].startswith("DOCUMENT_")):
        assert (row["severity"], row["artifact_id"], row["location"]) == (
            "warning", "DEMO-UC-001", {"source": "minimal", "path": "artifacts/use-cases.yaml"})
    records = {entry["record"]["id"]: entry["record"] for entry in report["graph"]["artifacts"]}
    assert records["DEMO-UC-001"]["documents"] == REFERENCES
    text = run("validate", documented, fmt="text")
    assert b"DOCUMENT_SECTION_MISSING" in text


# RSP-TST-326: documents never change graph, matrices or coverage; codes are not configurable.
def test_326_invariance_and_classification(documented, project_factory):
    report = run("validate", documented)
    plain = project_factory(name="plain", committed=False)
    shutil.rmtree(plain / "artifacts")
    shutil.copytree(documented / "artifacts", plain / "artifacts")
    shutil.copy(documented / "reqspindle.yaml", plain / "reqspindle.yaml")
    for path in (plain / "artifacts").iterdir():
        text = path.read_text(encoding="utf-8")
        front = text.startswith("---\n")
        data = yaml.safe_load(text.split("---\n")[1] if front else text)
        for record in data["artifacts"]:
            record.pop("documents")
        path.write_text(bundle("0.2", *data["artifacts"], markdown=front), encoding="utf-8")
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
        assert run("traceability", documented, "--matrix", matrix)["requirements"] == run(
            "traceability", plain, "--matrix", matrix)["requirements"]
    rules = subprocess.run([sys.executable, "-m", "reqspindle", "rules", "--format", "json"],
                           capture_output=True, check=True)
    assert json.loads(rules.stdout)["rules_version"] == "0.3"
    from reqspindle.rules import catalogue

    fixed = [rule for rule in catalogue(documents=True) if rule["category"] == "document"]
    assert [(r["code"], r["configurable"], r["waivable"], r["by_status"], r["defaults"][0]["severity"])
            for r in fixed] == [("DOCUMENT_REFERENCE_INVALID", False, False, False, "warning"),
                                ("DOCUMENT_SECTION_MISSING", False, False, False, "warning")]
    config = documented / "reqspindle.yaml"
    original = config.read_text()
    for extra in ("policies:\n  DOCUMENT_REFERENCE_INVALID:\n    severity: error\n",
                  "waivers:\n  - rule: DOCUMENT_SECTION_MISSING\n    artifact: DEMO-UC-001\n    rationale: x\n"):
        config.write_text(original.replace('config_version: "0.3"', 'config_version: "0.3"') + extra)
        rejected = run("validate", documented, code=1)
        assert [row["code"] for row in rejected["diagnostics"]] == ["CONFIG_INVALID"]
    for control in ("policies:\n  REQUIREMENT_WITHOUT_ORIGIN:\n    severity: error\n",
                    "waivers:\n  - rule: USE_CASE_WITHOUT_ACTOR\n    artifact: DEMO-UC-001\n    rationale: x\n"):
        config.write_text(original + control)  # the same configuration shape is valid for ordinary rules
        accepted = subprocess.run([sys.executable, "-m", "reqspindle", "validate", "--project", str(documented),
                                   "--format", "json"], capture_output=True)
        assert "CONFIG_INVALID" not in [row["code"] for row in json.loads(accepted.stdout)["diagnostics"]]
    config.write_text(original)


# RSP-TST-326: malformed field keeps structural semantics; unreadable is operational.
def test_326_malformed_and_unreadable(documented):
    path = documented / "artifacts/use-cases.yaml"
    original = path.read_text(encoding="utf-8")
    first, second = items(REFERENCES)
    path.write_text(yaml.safe_dump({"schema_version": "0.3", "artifacts": [dict(first, documents="x.md"), second]}),
                    encoding="utf-8")
    report = run("validate", documented, code=1)
    assert "ARTIFACT_SCHEMA_INVALID" in [row["code"] for row in report["diagnostics"]]
    assert report["report_version"] == "0.3" and report["graph"] is None
    path.write_text(original, encoding="utf-8")
    if os.geteuid() == 0:
        pytest.skip("Permission-based unreadability is not observable as root")
    guide = documented / "docs/guide.md"
    guide.chmod(0)
    try:
        report = run("validate", documented, code=2)
    finally:
        guide.chmod(0o644)
    assert [row["code"] for row in report["diagnostics"] if row["code"] == "INPUT_UNREADABLE"] == ["INPUT_UNREADABLE"]


# RSP-TST-327 / RSP-TST-328 / RSP-TST-330: catalogue, pages, links and bounded rendering.
def test_327_328_330_portal_documents(documented, tmp_path):
    out = tmp_path / "portal"
    result = run("build", documented, "--output-dir", str(out))
    assert (result["build_version"], result["generation"]["status"]) == ("0.4", "verified")
    guide, other = ("minimal", "docs/guide.md"), ("minimal", "docs/sub/other.md")
    routes = {key: route_for_document(*key) for key in (guide, other)}
    assert len(list((out / "documents").iterdir())) == 7
    assert len(json.loads((out / "manifest.json").read_text())["documents"]) == 5  # edge.md at exactly 1 MiB
    output = b"".join(tree(out).values())
    assert b"uniqueunselectedterm" not in output and b"# Large" not in output
    for name in ("index.html", "tree.html"):
        page = read_page(out / "documents", name)
        listed = [link for link in page.links if link.endswith(".html") and len(link) > 60]
        assert len(listed) == len(set(listed)) == 5, name
    notes = ("minimal", "docs/notes.md")
    routes[notes] = route_for_document(*notes)
    listing = (out / "documents/index.html").read_text()
    assert listing.index(Path(routes[other]).name) < listing.index(Path(routes[guide]).name) < listing.index(
        Path(routes[notes]).name)  # titles "Details", "Guide Title", "notes.md"
    assert "<details" in (out / "documents/tree.html").read_text()

    page = read_page(out, routes[guide])
    body = (out / routes[guide]).read_text()
    assert {"h-guide-title", "h-setup", "h-setup-1"} <= page.ids
    cafe = "u-" + sha256("café".encode()).hexdigest()[:24]
    assert cafe in page.ids and f'href="#{cafe}"' in body
    assert f'href="{Path(routes[guide]).name}#h-setup"' in body
    assert f'href="{Path(routes[other]).name}#h-details"' in body
    item = route_for_artifact("DEMO-UC-001")
    assert f'href="../{item}"' in body
    assert body.count("(link unavailable)") == 2
    assert 'href="https://example.org/x"' in body and "&lt;script&gt;" in body and "<script>alert" not in body
    assert "<table>" in body and body.count('class="mermaid-diagram"') == 2 and "print(&#34;code&#34;)" in body
    assert re.search(r'<img loading="lazy" src="\.\./media/[0-9a-f]{64}\.png" alt="authorized">', body)
    assert "unauthorized (Image omitted" in body
    assert "Section: Café" in body and "Whole document" in body and "Section: Setup" in body
    assert f'href="../{route_for_artifact("DEMO-ADR-001")}"' in body
    other_page = (out / routes[other]).read_text()
    assert "<h1>Details</h1>" in other_page and f'href="{Path(routes[guide]).name}#{cafe}"' in other_page
    assert "<h1>notes.md</h1>" in (out / routes[notes]).read_text()

    detail = (out / item).read_text()
    assert detail.index("Guide Title") < detail.index("../docs/missing.md")
    assert "(unavailable: section missing)" in detail and "(unavailable: outside source)" in detail
    assert f'href="../{routes[guide]}#{cafe}"' in detail
    requirement = (out / route_for_artifact("DEMO-REQ-001")).read_text()
    assert f'href="../{routes[guide]}#h-setup"' in requirement
    assert "unselected (link unavailable)" in requirement
    search = (out / "search/index.html").read_text()
    assert 'data-view="search"' in search and 'action="index.html"' in search
    assert 'action="../search/index.html"' in detail


# RSP-TST-331: deterministic, relocatable, committed-match provenance and publication.
def test_331_provenance_and_publication(documented, tmp_path):
    first, second = tmp_path / "a", tmp_path / "b"
    one = run("build", documented, "--output-dir", str(first))
    two = run("build", documented, "--output-dir", str(second))
    assert one == two and tree(first) == tree(second)
    assert str(documented).encode() not in b"".join(tree(first).values())
    manifest = json.loads((first / "manifest.json").read_text())
    proof = json.loads((first / "generation.json").read_text())
    assert (manifest["manifest_version"], proof["domain"]) == ("0.3", "reqspindle-generation-v4")
    raw = (documented / "docs/guide.md").read_bytes()
    assert {"source": "minimal", "path": "docs/guide.md", "size": len(raw),
            "sha256": sha256(raw).hexdigest(), "provenance": "committed_match"} in manifest["documents"]
    assert manifest["documents"] == proof["input"]["documents"]["files"]
    assert one["publication"]["eligible"] is True

    (documented / "docs/guide.md").write_text(GUIDE + "\nchanged\n", encoding="utf-8")
    dirty = run("build", documented, "--output-dir", str(tmp_path / "c"), "--allow-dirty")
    assert "DOCUMENT_NOT_COMMITTED" in dirty["publication"]["reasons"]
    assert not dirty["publication"]["eligible"]
    labelled = (tmp_path / "c" / route_for_document("minimal", "docs/guide.md")).read_text()
    assert "Not established as committed" in labelled
    git(documented, "checkout", "--", "docs/guide.md")
    (documented / "docs/new.md").write_text("# New\n", encoding="utf-8")
    path = documented / "artifacts/use-cases.yaml"
    path.write_text(path.read_text().replace("- ../docs/guide.md#nope", "- ../docs/new.md"))
    git(documented, "add", "artifacts/use-cases.yaml")
    git(documented, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
        "commit", "-qm", "Reference an untracked document")
    untracked = run("build", documented, "--output-dir", str(tmp_path / "d"), "--allow-dirty")
    files = json.loads((tmp_path / "d/manifest.json").read_text())["documents"]
    assert {row["path"]: row["provenance"] for row in files}["docs/new.md"] == "unknown"
    assert "DOCUMENT_NOT_COMMITTED" in untracked["publication"]["reasons"]
    gated = run("build", documented, "--output-dir", str(tmp_path / "e"), "--allow-dirty",
                "--require-publishable", code=1)
    assert gated["status"] == "gate_rejected"


# Released versions remain for runs without document declarations (RSP-REQ-297, D8).
def test_released_versions_without_documents(project_factory, tmp_path):
    project = project_factory()
    assert run("validate", project)["report_version"] == "0.3"
    result = run("build", project, "--output-dir", str(tmp_path / "out"))
    assert result["build_version"] == "0.2"
    assert json.loads((tmp_path / "out/manifest.json").read_text())["manifest_version"] == "0.1"
    assert json.loads((tmp_path / "out/generation.json").read_text())["domain"] == "reqspindle-generation-v2"
    assert json.loads((tmp_path / "out/portal.json").read_text())["schema_version"] == "0.2"
    assert (tmp_path / "out/documents/index.html").exists()


# Federated confinement, identities per source, successor federated versions (RSP-REQ-345-347, 354).
def test_325_331_federated_sources(project_factory, tmp_path):
    integration = tmp_path / "integration"
    integration.mkdir()
    for key in ("first", "second"):
        root = project_factory(name=key, committed=False)
        shutil.rmtree(root / "artifacts")
        (root / "records").mkdir()
        (root / "docs").mkdir()
        (root / "docs/guide.md").write_text(f"# {key.capitalize()} guide\n\nfederatedterm\n")
        references = ["../docs/guide.md"] + (["../../second/docs/guide.md"] if key == "first" else [])
        (root / "records/items.yaml").write_text(yaml.safe_dump({"schema_version": "0.3", "artifacts": [
            {"id": f"{key.upper()}-REQ-001", "type": "requirement", "title": key, "status": "draft",
             "description": "Fixture.", "documents": references}]}))
        (root / "reqspindle.yaml").write_text(yaml.safe_dump({
            "config_version": "0.4", "context": "federated-source", "project": key,
            "sources": [{"key": key, "path": ".", "namespaces": [key.upper()], "include": ["records/*.yaml"]}],
        }))
        commit(root)
    (integration / "reqspindle.yaml").write_text(yaml.safe_dump({
        "config_version": "0.4", "context": "federated-project", "project": "Federated documents",
        "sources": {"second": "../second", "first": "../first"},
    }, sort_keys=False))
    report = run("validate", integration)
    assert report["report_version"] == "0.6"
    assert document_warnings(report) == [
        ("DOCUMENT_REFERENCE_INVALID", "../../second/docs/guide.md", "outside_source")]
    result = run("build", integration, "--output-dir", str(tmp_path / "portal"), "--allow-dirty")
    assert (result["build_version"], result["generation"]["status"]) == ("0.5", "verified")
    manifest = json.loads((tmp_path / "portal/manifest.json").read_text())
    assert manifest["manifest_version"] == "0.4"
    assert [(row["source"], row["path"], row["provenance"]) for row in manifest["documents"]] == [
        ("first", "docs/guide.md", "committed_match"), ("second", "docs/guide.md", "committed_match")]
    proof = json.loads((tmp_path / "portal/generation.json").read_text())
    assert proof["domain"] == "reqspindle-generation-v8"
    assert proof["input"]["documents"]["source_order"] == ["second", "first"]
    out = tmp_path / "portal"
    listed = (out / "documents/index.html").read_text()
    assert re.findall(r'<h2 id="document-source-[a-z]+">([a-z]+)</h2>', listed) == ["second", "first"]
    listed_tree = (out / "documents/tree.html").read_text().split('<div class="document-tree">', 1)[1]
    assert listed_tree.index("<span>second</span>") < listed_tree.index("<span>first</span>")
    local_out = tmp_path / "local"
    local_build = run("build", tmp_path / "first", "--output-dir", str(local_out))
    assert (local_build["build_version"], local_build["generation"]["status"]) == ("0.5", "verified")
    local_proof = json.loads((local_out / "generation.json").read_text())
    assert local_proof["domain"] == "reqspindle-generation-v5"
    assert "source_order" not in local_proof["input"]["documents"]
    assert len({route_for_document("first", "docs/guide.md"), route_for_document("second", "docs/guide.md")}) == 2
    local = run("validate", tmp_path / "first")
    assert local["report_version"] == "0.6"


# RSP-TST-332 (automated part): the installed guide example validates as documented.
def test_332_guide_example(project_factory):
    from importlib.resources import files

    guide = files("reqspindle").joinpath("guides", "engineering-guide.md").read_text(encoding="utf-8")
    section = guide.split("## Engineering documents", 1)[1].split("\n## ", 1)[0]
    example = yaml.safe_load(section.split("```yaml\n", 1)[1].split("```", 1)[0])
    project = project_factory(committed=False)
    (project / "artifacts/health-check.md").unlink()
    (project / "artifacts/use-cases.yaml").write_text(yaml.safe_dump(example))
    (project / "docs/architecture").mkdir(parents=True)
    (project / "docs/architecture/audit.md").write_text("# Audit\n\n## Retention period\n\nKeep logs.\n")
    commit(project)
    report = run("validate", project)
    assert report["report_version"] == "0.5" and document_warnings(report) == []
    # The init layout note: documents outside include patterns, referenced from docs/requirements.
    initialized = project.parent / "initialized"
    subprocess.run(["git", "init", "-q", str(initialized)], check=True)
    subprocess.run([sys.executable, "-m", "reqspindle", "init", "--project", str(initialized), "--name", "Init",
                    "--namespace", "DEMO"], check=True, capture_output=True)
    (initialized / "docs/design").mkdir()
    (initialized / "docs/design/audit.md").write_text("# Audit\n\n## Retention period\n")
    record = dict(example["artifacts"][0], documents=["../design/audit.md", "../design/audit.md#retention-period"])
    (initialized / "docs/requirements/requirements.yaml").write_text(
        yaml.safe_dump({"schema_version": "0.3", "artifacts": [record]}))
    commit(initialized)
    report = run("validate", initialized)
    assert report["report_version"] == "0.5" and document_warnings(report) == []
    (initialized / "docs/architecture/audit.md").write_text("# Audit\n")
    assert "MARKDOWN_INVALID" in [row["code"] for row in run("validate", initialized, code=1)["diagnostics"]]
    for token in ("DOCUMENT_REFERENCE_INVALID", "DOCUMENT_SECTION_MISSING", "1 MiB", "1,000", "16 MiB",
                  "outside_source", "portal.resources.include", "DOCUMENT_NOT_COMMITTED", "#caf%C3%A9",
                  "artifacts/requirements.yaml", "../design/audit.md", "artifact_id"):
        assert token in section, token


def declaring_items(page):
    """The list items of a document page's Declaring items section."""
    section = page.split('<h2 id="referring">', 1)[1].split("</section>", 1)[0]
    return re.findall(r"<li>(.*?)</li>", section)


# RSP-REQ-350 / RSP-TST-327 (review finding F1): missing-section references keep the reverse link.
def test_350_327_missing_section_reverse_navigation(documented, tmp_path):
    out = tmp_path / "portal"
    run("build", documented, "--output-dir", str(out))
    item = f'href="../{route_for_artifact("DEMO-UC-001")}"'

    only = route_for_document("minimal", "docs/section-only.md")
    page = (out / only).read_text()
    assert declaring_items(page) == [
        f'<a {item}><strong>DEMO-UC-001</strong> Check the service</a> · '
        '<span class="unavailable-document">Section unavailable: #absent (section missing)</span>']
    assert 'href="#' not in page.split('<h2 id="referring">', 1)[1].split("</section>", 1)[0]
    assert Path(only).name in (out / "documents/index.html").read_text()
    assert Path(only).name in (out / "documents/tree.html").read_text()

    rows = declaring_items((out / route_for_document("minimal", "docs/guide.md")).read_text())
    mine = [row for row in rows if item in row]
    assert len(mine) == 5  # authored order: whole, two equivalent Café sections, Setup (2nd), missing
    assert "Whole document" in mine[0] and 'href="#h-setup-1"' in mine[3]
    assert mine[4].endswith('<span class="unavailable-document">Section unavailable: #nope (section missing)</span>')
    assert "h-nope" not in mine[4]
    assert any(f'href="../{route_for_artifact("DEMO-ADR-001")}"' in row and 'href="#h-setup"' in row for row in rows)

    detail = (out / route_for_artifact("DEMO-UC-001")).read_text()
    entry = detail.split("../docs/section-only.md#absent", 1)[0].rsplit("<li>", 1)[1] + "../docs/section-only.md#absent"
    entry += detail.split("../docs/section-only.md#absent", 1)[1].split("</li>", 1)[0]
    assert f'href="../{only}"' in entry and "#h-absent" not in entry and "(unavailable: section missing)" in entry
