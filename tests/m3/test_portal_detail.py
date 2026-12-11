"""RSP-TST-135–138 artifact presentation and raster inventory."""

import hashlib
import json

from PIL import Image

from conftest import commit
from test_portal_build import build
from test_portal_consultation import route


def test_detail_media_provenance_and_publication(project_factory, tmp_path):
    project = project_factory("all-types")
    config = project / "reqspindle.yaml"
    names = ["diagram.png", "photo.jpg", "view.webp", "invalid.png", "escape.png",
             "large.png", "dimensions.png", "unused.png", "missing.png"]
    config.write_text(config.read_text().replace('"0.1"', '"0.3"')
                      + "portal:\n  resources:\n    include: " + json.dumps(["artifacts/" + n for n in names]) + "\n")
    directory = project / "artifacts"
    for name in (*names[:3], "unused.png", "unauthorized.png"):
        Image.new("RGB", (4, 3), "navy").save(directory / name)
    (directory / "invalid.png").write_bytes(b"not an image")
    (directory / "large.png").write_bytes(b"x" * (8 * 1024 * 1024 + 1))
    Image.new("1", (8193, 1)).save(directory / "dimensions.png")
    (directory / "vector.svg").write_text("<svg/>")
    outside = tmp_path / "outside.png"
    Image.new("RGB", (4, 3)).save(outside)
    (directory / "escape.png").symlink_to(outside)
    catalogue = directory / "catalogue.yaml"
    original = catalogue.read_text()
    markdown = """# Diagram
| A | B |
| --- | --- |
| 1 | 2 |

> Quoted

- Item

```
sample code
```

[Use case](ALL-UC-001) [Unavailable](missing.md)
<script>raw payload</script>

"""
    markdown += "\n".join(f"![{name}]({name})" for name in (*names[:7], "missing.png", "vector.svg", "unauthorized.png"))
    markdown += "\n![remote](https://example.invalid/x.png)\n![traversal](../outside.png)"
    block = "\n".join("      " + line for line in markdown.splitlines())
    catalogue.write_text(original.replace("    title: Report readiness\n", f"    title: Report readiness\n    body: |-\n{block}\n"))
    commit(project)

    out = tmp_path / "clean"
    code, report = build(project, out, "--allow-dirty", "--require-publishable")
    assert code == 0, report
    manifest = json.loads((out / "manifest.json").read_text())
    assert {row["path"] for row in manifest["resources"]} == {"artifacts/" + n for n in names[:3]}
    for row in manifest["resources"]:
        assert row["provenance"] == "committed_match"
        assert hashlib.sha256((project / row["path"]).read_bytes()).hexdigest() == row["sha256"]
    assert len(list((out / "media").iterdir())) == 3
    assert build(project, tmp_path / "repeat", "--allow-dirty", "--require-publishable") == (code, report)
    html = (out / route("ALL-REQ-001")).read_text()
    assert '<h2 id="authored">Description</h2>' in html
    assert 'id="interactive"' not in html
    assert 'data-relation="allocated_to"' in html
    assert 'Relationship details' in html and 'lifecycle-badge' in html
    assert 'ACTIVE_ARTIFACT_REFERENCES_OBSOLETE' in html
    assert 'A non-obsolete artifact references an obsolete artifact.' in html
    assert html.count("<img ") == 3
    for authored in ("<h3>Diagram</h3>", "<table>", "<blockquote>", "sample code", "link unavailable",
                     "&lt;script&gt;raw payload", "Allocated to components", "Verified by"):
        assert authored in html
    assert route("ALL-UC-001").split("/")[-1] in html
    assert "<script>raw payload" not in html

    Image.new("RGB", (5, 3), "green").save(directory / "diagram.png")
    code, result = build(project, tmp_path / "dirty", "--allow-dirty", "--require-publishable")
    assert code == 1, result
    assert "MEDIA_NOT_COMMITTED" in result["publication"]["reasons"]
