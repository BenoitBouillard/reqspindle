"""RSP-TST-057/059/062 fixtures for explicit media and inventory boundaries."""

from base64 import b64decode
from hashlib import sha256
from io import BytesIO

from PIL import Image
import pytest

from reqspindle.filesystem import open_directory
from reqspindle.portal.inventory import StageSink, verify_inventory
from reqspindle.portal.resources import collect_resources, image_references, logical_media_path


def test_collects_only_admitted_referenced_static_bytes(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    with BytesIO() as data:
        Image.new("RGB", (4, 4), "red").save(data, format="PNG")
        raw = data.getvalue()
    (docs / "ok.png").write_bytes(raw)
    (docs / "unused.png").write_bytes(raw)
    (docs / "bad.png").write_bytes(raw[:-1])
    graph = {"artifacts": [{
        "location": {"source": "repo", "path": "docs/origin.md"},
        "record": {"body": (
            "![ok](ok.png) ![broken](bad.png) ![remote](https://example.invalid/x.png) "
            "![other](../elsewhere.png) ![missing](missing.png)"
        )},
    }]}
    refs = image_references(graph)
    with open_directory(tmp_path) as root:
        records = collect_resources(root, refs, ["docs/*.png"],
                                    lambda source, path, raw, digest: "supplemental")
    by_path = {(record.get("resource") or record)["path"]: record for record in records}
    record = by_path["docs/ok.png"]
    assert b64decode(record["bytes_base64"], validate=True) == raw
    assert record["resource"]["sha256"] == sha256(raw).hexdigest()
    assert by_path["docs/bad.png"]["reason"] == "RESOURCE_INVALID"
    assert by_path["docs/missing.png"]["reason"] == "RESOURCE_MISSING"
    assert by_path["elsewhere.png"]["reason"] == "RESOURCE_UNAUTHORIZED"
    assert len(records) == 4


@pytest.mark.parametrize("name", ["../../escape.png", "%2Fetc/passwd", "C:/file.png",
                                  "https://example.invalid/x.png", ".git/config", "x.png?"])
def test_confined_resources_reject_unsafe_reference(name):
    assert logical_media_path("docs/source.md", name) is None


def test_inventory_checks_exact_bytes_order_paths_and_directory_set():
    emitted = {}
    sink = StageSink(emitted.__setitem__)
    sink.write("docs/index.html", b"page\n")
    sink.write("index.html", b"start\n")
    entries = sink.entries()
    expected = [entry.wire() for entry in entries]
    assert verify_inventory(expected, reversed(entries), ["docs"]) == entries
    with pytest.raises(ValueError):
        verify_inventory(expected, entries, ["docs", "extra"])
    with pytest.raises(ValueError):
        verify_inventory([expected[1], expected[0]], entries, ["docs"])
    for path in ("../escape", "manifest.json", "docs", "DOCS/index.html", "con.txt"):
        with pytest.raises(ValueError):
            sink.write(path, b"")
    assert set(emitted) == {"docs/index.html", "index.html"}


def test_markdown_emits_only_inert_authored_values_and_admitted_urls():
    from reqspindle.portal.render import Media, render_markdown

    source = (
        "# Title\n\n<script>alert(1)</script>\n\n"
        "~~old~~ and **bold**. [safe](https://example.invalid/path) "
        "[blocked](https://name:secret@example.invalid/path)\n\n"
        "![pass](ok.png) ![blocked](https://example.invalid/remote.png)"
    )
    fragment = render_markdown(
        source, resolve_link=lambda _: None,
        resolve_image=lambda src: Media("../media/ok.png") if src == "ok.png" else Media(status="Denied"),
    )
    assert "<h1>Title</h1>" in fragment
    assert "<s>old</s>" in fragment and "<strong>bold</strong>" in fragment
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in fragment
    assert "rel=\"noopener noreferrer\"" in fragment
    assert "name:secret" not in fragment
    assert "<img src=\"../media/ok.png\" alt=\"pass\">" in fragment
    assert "blocked (Denied)" in fragment
    assert "remote.png" not in fragment


def test_generation_proof_excludes_only_operational_output_path():
    import json
    from pathlib import Path

    from reqspindle.portal.canonical import freeze
    from reqspindle.portal.identity import generation_proof, manifest_for_proof

    path = (Path(__file__).resolve().parents[2] /
            "docs/planning/m3-implementation/fixtures/normalized-input-1.valid.json")
    data = json.loads(path.read_bytes())
    proof, encoded, digest = generation_proof(freeze(data), generator_version="0.3.0")
    data["portal_options"]["output_dir"]["value"] = "elsewhere"
    assert generation_proof(freeze(data), generator_version="0.3.0")[1:] == (encoded, digest)
    assert generation_proof(freeze(data), generator_version="0.3.1")[2] != digest

    files = {}
    sink = StageSink(files.__setitem__)
    sink.write("generation.json", encoded)
    manifest = manifest_for_proof(proof, sink.entries())
    assert manifest["generation_id"] == digest
    assert manifest["inventory"][0]["sha256"] == digest
    with pytest.raises(ValueError):
        manifest_for_proof(proof, ())


def test_committed_media_provenance_compares_exact_unfiltered_blob(project_factory):
    from conftest import commit, git

    from reqspindle.git_source import committed_media_classifier

    project = project_factory()
    media = project / "artifacts" / "asset.png"
    media.write_bytes(b"trusted bytes")
    (project / ".gitattributes").write_text("*.png text eol=crlf\n", encoding="utf-8")
    commit(project)
    head = git(project, "rev-parse", "HEAD")
    with open_directory(project) as directory:
        with committed_media_classifier(directory, head) as classify:
            assert classify("repo", "artifacts/asset.png", b"trusted bytes", None) == "committed_match"
            assert classify("repo", "artifacts/asset.png", b"changed bytes", None) == "supplemental"
            assert classify("repo", "artifacts/wildcard*.png", b"untracked", None) == "supplemental"
        with committed_media_classifier(directory, "0" * 40) as classify:
            assert classify("repo", "artifacts/asset.png", b"trusted bytes", None) == "unknown"
