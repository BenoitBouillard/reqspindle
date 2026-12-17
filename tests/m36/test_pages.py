"""M3.6 generated page oracles: artifact detail (RSP-TST-135), documents (RSP-TST-327), shell and assets."""

import json
from pathlib import Path
import re
import subprocess
import sys

import pytest
import yaml

from conftest import commit
from reqspindle.documents import headings
from reqspindle.portal.identity import route_for_artifact, route_for_document

DOCUMENTS = {
    "title.md": "# The [Guide](many.md) *Title*\n\n## Intro\n\nText.\n\n### Deep\n\n## Intro\n",
    "intro.md": "Preface before the first heading.\n\n# Heading After\n\n## Sub\n",
    "many.md": "# One\n\n# 1. Two\n\n## 2.1 Sub\n\n# One\n",
    "h2only.md": "## Only\n\n### Child\n",
    "plain.md": "Plain notes without headings.\n",
    "mixed.md": "# Alpha\n\n## Beta\n\n# Gamma\n\n### Delta\n\n# Alpha\n",
    "jump.md": "Lead text.\n\n## Part\n\n#### Detail\n\n## Part\n",
}


def run(command, project, *args):
    result = subprocess.run([sys.executable, "-m", "reqspindle", command, "--project", str(project),
                             "--format", "json", *args], cwd=Path(project).parent, capture_output=True)
    assert result.returncode == 0, (result.stdout[-4000:], result.stderr[-4000:])
    return json.loads(result.stdout)


@pytest.fixture(scope="module")
def portal(tmp_path_factory):
    from conftest import ROOT, git
    import shutil

    project = tmp_path_factory.mktemp("m36") / "project"
    shutil.copytree(ROOT / "examples" / "minimal", project)
    git(project, "init", "-q")
    config = project / "reqspindle.yaml"
    config.write_text(config.read_text().replace('"0.1"', '"0.3"'))
    (project / "artifacts/health-check.md").unlink()
    records = [
        {"id": "DEMO-UC-001", "type": "use_case", "title": "Check the service", "status": "draft",
         "description": "An operator checks the service.", "tags": ["alpha", "beta"],
         "documents": [f"../docs/{name}" for name in DOCUMENTS] + ["../docs/title.md#intro-1"]},
        {"id": "DEMO-REQ-001", "type": "requirement", "title": "Respond", "status": "approved",
         "description": "The service shall respond.", "body": "Body with **Markdown**.",
         "relationships": [{"type": "addresses", "target": "DEMO-UC-001"}]},
    ]
    (project / "artifacts/use-cases.yaml").write_text(
        yaml.safe_dump({"schema_version": "0.3", "artifacts": records}), encoding="utf-8")
    (project / "docs").mkdir()
    for name, text in DOCUMENTS.items():
        (project / "docs" / name).write_text(text, encoding="utf-8")
    commit(project)
    out = project.parent / "portal"
    run("build", project, "--output-dir", str(out))
    return out


def page(portal, name):
    return (portal / route_for_document("minimal", f"docs/{name}")).read_text(encoding="utf-8")


def anchors(name):
    return [item.anchor for item in headings(DOCUMENTS[name])]


def contents(html):
    return re.findall(r'href="#([^"]+)"', html.split('<nav class="document-contents"', 1)[1].split("</nav>", 1)[0])


def body(html):
    return html.split('<article class="artifact-markdown document-markdown"', 1)[1].split("</article>", 1)[0]


# RSP-REQ-349 / RSP-TST-327: a genuine leading heading is the title, once, with links, formatting and anchor.
def test_349_327_leading_title(portal):
    html = page(portal, "title.md")
    title, intro, deep, intro_again = anchors("title.md")
    h1 = re.search(r"<h1[^>]*>.*?</h1>", html, re.S).group(0)
    assert h1 == (f'<h1 id="{title}">The <a href="{Path(route_for_document("minimal", "docs/many.md")).name}">'
                  'Guide</a> <em>Title</em></h1>')
    assert "<title>The Guide Title · ReqSpindle</title>" in html
    assert contents(html) == [intro, deep, intro_again]
    text = body(html)
    assert "Title" not in text and title not in text
    assert f'<h2 id="{intro}">Intro</h2>' in text and f'<h3 id="{deep}">Deep</h3>' in text
    assert f'<h2 id="{intro_again}">Intro</h2>' in text
    # Contents is open; declaring items and provenance are collapsed by default.
    assert re.search(r'<details class="detail-section document-section" open>\s*<summary[^>]*>.*?id="contents"', html, re.S)
    for heading in ("referring", "document-provenance"):
        assert re.search(r'<details class="detail-section document-section">\s*<summary[^>]*>.*?id="' + heading, html, re.S)
    assert "<aside" not in html
    # Declaring items keep their section scope and count.
    assert 'Declaring items <span class="relationship-count">2</span>' in html
    assert f'href="#{intro_again}">Section: Intro</a>' in html


def test_349_327_heading_after_content_and_levels(portal):
    html = page(portal, "intro.md")
    heading, sub = anchors("intro.md")
    assert "<h1>Heading After</h1>" in html
    assert contents(html) == [heading, sub]
    assert f'<h2 id="{heading}">Heading After</h2>' in body(html) and f'<h3 id="{sub}">Sub</h3>' in body(html)

    html = page(portal, "many.md")
    one, two, sub, one_again = anchors("many.md")
    assert one_again == one + "-1"
    assert f'<h1 id="{one}">One</h1>' in html
    assert contents(html) == [two, sub, one_again]
    assert f'<h2 id="{two}">1. Two</h2>' in body(html) and f'<h3 id="{sub}">2.1 Sub</h3>' in body(html)
    assert f'<h2 id="{one_again}">One</h2>' in body(html)

    # No newly skipped level: a level-two title followed by level three starts the body at h2.
    html = page(portal, "h2only.md")
    only, child = anchors("h2only.md")
    assert f'<h1 id="{only}">Only</h1>' in html and f'<h2 id="{child}">Child</h2>' in body(html)

    html = page(portal, "plain.md")
    assert "<h1>plain.md</h1>" in html and "<p>No headings.</p>" in html


# RSP-REQ-167 / RSP-TST-135: one content flow, header metadata once, retained anchors, closed technical section.
def test_167_135_artifact_detail(portal):
    html = (portal / route_for_artifact("DEMO-UC-001")).read_text(encoding="utf-8")
    assert "<aside" not in html and "Properties" not in html
    header = html.split('<p id="overview"', 1)[1].split("</p>", 1)[0]
    assert "DEMO-UC-001" in header and "Use case" in header and "Tags: alpha, beta" in header
    # RSP-REQ-167 (M3.7): a complete, empty diagnostic population gives a plain, unlinked summary that keeps the
    # diagnostics fragment, and no separate diagnostics section.
    assert "Milestone" not in header and 'href="#diagnostics"' not in header
    assert '<span id="diagnostics">No selected diagnostics</span>' in header
    assert "detail-diagnostics-section" not in html and html.count('id="diagnostics"') == 1
    assert "Explore artifact diagnostics" not in html
    order = [html.index(f'id="{anchor}"') for anchor in
             ("overview", "diagnostics", "authored", "documents", "relationships", "provenance", "availability",
              "normalized")]
    assert order == sorted(order)
    technical = html.split('<details class="detail-section detail-technical">', 1)[1].split("</details>\n    </div>", 1)[0]
    for anchor in ("provenance", "availability", "normalized"):
        assert f'id="{anchor}"' in technical
    assert "<dt>Milestone</dt><dd>Inapplicable</dd>" in technical.replace("\n", "").replace("  ", "")
    record = re.search(r'<h3 id="normalized">Normalized record</h3>\s*<pre>(.*?)</pre>', html, re.S).group(1)
    assert json.loads(record.replace("&#34;", '"').replace("&quot;", '"'))["id"] == "DEMO-UC-001"

    requirement = (portal / route_for_artifact("DEMO-REQ-001")).read_text(encoding="utf-8")
    header = requirement.split('<p id="overview"', 1)[1].split("</p>", 1)[0]
    assert "Milestone: Absent" in header and "Tags: Absent" in header
    assert requirement.index('id="diagnostics"') < requirement.index('id="authored"')
    assert requirement.index('id="authored"') < requirement.index('id="coverage"') < requirement.index('id="relationships"')
    assert "Test coverage" not in requirement.split('id="authored"', 1)[1].split('id="coverage"', 1)[0]


# RSP-REQ-355 / RSP-TST-333 and RSP-REQ-153 / RSP-TST-124: local head script, toggle, unchanged CSP.
def test_355_153_shell_assets(portal):
    manifest = json.loads((portal / "manifest.json").read_text())
    inventory = {row["path"] for row in manifest["inventory"]}
    html = (portal / route_for_artifact("DEMO-UC-001")).read_text(encoding="utf-8")
    head = re.search(r'<script src="(\.\./assets/[0-9a-f]{64}\.js)"></script>', html).group(1)
    assert head.removeprefix("../") in inventory
    assert html.index(head) < html.index("<body>")
    script = (portal / head.removeprefix("../")).read_text()
    assert "localStorage" in script and "fetch(" not in script and "XMLHttpRequest" not in script
    assert 'data-portal-root="../index.html"' in html
    assert 'data-portal-root="index.html"' in (portal / "index.html").read_text()
    assert '<button type="button" class="nav-toggle icon-label" aria-pressed="false">' in html
    assert ("default-src 'none'; script-src 'self'; style-src 'self'; style-src-elem 'self' 'unsafe-inline'; "
            "style-src-attr 'unsafe-inline'; img-src 'self' blob:; connect-src 'self'; worker-src 'self'; "
            "base-uri 'none'; form-action 'self'; object-src 'none'") in html
    traceability = re.search(r'href="\.\./traceability/index\.html"[^>]*>(.*?)</a>', html, re.S).group(1)
    requirements = re.search(r'href="\.\./catalogue/requirement/index\.html"[^>]*>(.*?)</a>', html, re.S).group(1)
    assert "#grid-2x2-check" in traceability and "#list-checks" in requirements


# M3.6 G3 review F-03: mixed structures follow the authored outline below the title, without skipped levels.
def test_349_327_mixed_heading_levels(portal):
    html = page(portal, "mixed.md")
    alpha, beta, gamma, delta, alpha_again = anchors("mixed.md")
    assert f'<h1 id="{alpha}">Alpha</h1>' in html
    assert contents(html) == [beta, gamma, delta, alpha_again]
    text = body(html)
    for anchor, tag, label in ((beta, "h2", "Beta"), (gamma, "h2", "Gamma"), (delta, "h3", "Delta"),
                               (alpha_again, "h2", "Alpha")):
        assert f'<{tag} id="{anchor}">{label}</{tag}>' in text
    html = page(portal, "jump.md")
    part, detail, part_again = anchors("jump.md")
    assert "<h1>Part</h1>" in html and contents(html) == [part, detail, part_again]
    text = body(html)
    assert f'<h2 id="{part}">Part</h2>' in text and f'<h3 id="{detail}">Detail</h3>' in text
    assert f'<h2 id="{part_again}">Part</h2>' in text
    # Every document page: no heading level is skipped after the page title.
    for name in DOCUMENTS:
        levels = [int(level) for level in re.findall(r"<h([1-6])[ >]", page(portal, name).split("</header>", 1)[-1])]
        assert all(b <= a + 1 for a, b in zip(levels, levels[1:])), (name, levels)


# M3.6 G3 review: a listing page whose duplicate heading is removed keeps the #records anchor.
def test_records_anchor_retained(portal):
    html = (portal / "provenance/index.html").read_text(encoding="utf-8")
    assert '<h2 id="records">' not in html and 'id="records" aria-label=' in html
