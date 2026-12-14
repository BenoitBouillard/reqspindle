"""RSP-TST-059/062/063 inventory, identity and byte readback controls."""

from hashlib import sha256
import json
from pathlib import Path

import pytest

from reqspindle.filesystem import open_directory
from reqspindle.portal.identity import manifest_for_proof
from reqspindle.portal.input import freeze_input
from reqspindle.portal.inventory import StageSink
from reqspindle.portal.stage_verification import verify_staged_inventory
from reqspindle.portal.static import render_status_pages
from reqspindle.report import render_json
from reqspindle.rules import catalogue

FIXTURE = (Path(__file__).resolve().parents[2] /
           "docs/planning/m3-implementation/fixtures/normalized-input-1.valid.json")


@pytest.fixture
def stage(tmp_path):
    def write(path, data):
        file = tmp_path / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)

    sink = StageSink(write)
    data = json.loads(FIXTURE.read_bytes())
    # The staging tests consume an evaluator result with the current catalogue.
    data.update(input_version=2, catalogue=catalogue(), coverage=None,
                coverage_policy=None, traceability_facts=None)
    render_status_pages(freeze_input(data), sink, generator_version="0.3.0")
    proof = (tmp_path / "generation.json").read_bytes()
    manifest = render_json(manifest_for_proof(json.loads(proof), sink.entries()))
    write("manifest.json", manifest)
    return tmp_path, proof, manifest, sink.entries()


def test_staged_inventory_reads_exact_bytes(stage):
    root, proof, manifest, entries = stage
    with open_directory(root) as directory:
        settled = verify_staged_inventory(directory, proof, entries)
    assert settled.manifest_digest == sha256(manifest).hexdigest()
    assert settled.content_fingerprint == json.loads(manifest)["content_fingerprint"]
    assert [row.path for row in settled.entries] == [row["path"] for row in json.loads(manifest)["inventory"]]


@pytest.mark.parametrize("modification", ["edited", "missing", "extra", "empty-directory",
                                          "manifest", "hardlink"])
def test_staged_inventory_fails_closed(stage, modification, tmp_path_factory):
    root, proof, manifest, entries = stage
    file = root / "index.html"
    if modification == "edited":
        raw = file.read_bytes()
        file.write_bytes(b"X" + raw[1:])
    elif modification == "missing":
        file.unlink()
    elif modification == "extra":
        (root / "extra.html").write_bytes(b"extra")
    elif modification == "empty-directory":
        (root / "empty").mkdir()
    elif modification == "hardlink":
        sibling = tmp_path_factory.mktemp("link") / "alias"
        try:
            sibling.hardlink_to(file)
        except OSError:
            pytest.skip("Filesystem does not support hard links")
    else:
        record = json.loads(manifest)
        record["content_fingerprint"] = "0" * 64
        (root / "manifest.json").write_bytes(render_json(record))
    with open_directory(root) as directory, pytest.raises(ValueError):
        verify_staged_inventory(directory, proof, entries)


def test_rehashed_portal_data_cannot_invent_a_bootstrap_fact(stage):
    from reqspindle.portal.inventory import InventoryEntry

    root, proof, _, entries = stage
    bootstrap = root / "portal.json"
    document = json.loads(bootstrap.read_bytes())
    document["facts"]["qualification"]["conditional_eligible"] = False
    mutated = render_json(document)
    bootstrap.write_bytes(mutated)
    forged_entries = tuple(
        InventoryEntry(row.path, len(mutated), sha256(mutated).hexdigest()) if row.path == "portal.json" else row
        for row in entries
    )
    (root / "manifest.json").write_bytes(render_json(manifest_for_proof(json.loads(proof), forged_entries)))
    with open_directory(root) as directory, pytest.raises(ValueError, match="Bootstrap differs"):
        verify_staged_inventory(directory, proof, forged_entries)
