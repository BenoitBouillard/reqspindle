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
