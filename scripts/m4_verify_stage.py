"""Reopen verified stages and challenge an authenticated traceability handoff."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from reqspindle.filesystem import open_directory
from reqspindle.portal.identity import manifest_for_proof, validate_proof
from reqspindle.portal.inventory import InventoryEntry
from reqspindle.portal.stage_verification import verify_staged_inventory
from reqspindle.report import render_json


def files(root):
    manifest = json.loads((root / "manifest.json").read_bytes())
    proof = (root / "generation.json").read_bytes()
    validate_proof(json.loads(proof))
    entries = [InventoryEntry(**row) for row in manifest["inventory"]]
    return manifest, proof, entries


def verify_existing(source):
    manifest, proof, entries = files(source)
    with open_directory(source) as root:
        observed = verify_staged_inventory(root, proof, tuple(entries))
    assert observed.content_fingerprint == manifest["content_fingerprint"]
    return json.loads(proof)["domain"]


def mutate_stage(root, fault):
    _, proof_raw, original = files(root)
    entries = {row.path: row for row in original}
    proof = json.loads(proof_raw)

    def decode(reference):
        return json.loads((root / reference["path"]).read_bytes())

    def replace(reference, document):
        raw = render_json(document)
        old = reference["path"]
        digest = sha256(raw).hexdigest()
        path = f"trace/{digest}.json" if old.startswith("trace/") else old
        (root / old).unlink()
        del entries[old]
        (root / path).write_bytes(raw)
        entry = entries[path] = InventoryEntry(path, len(raw), digest)
        reference.update(entry.wire())

    bootstrap = {"path": "portal.json"}
    boot = decode(bootstrap)
    pointer = boot["traceability_index"]
    index = decode(pointer)
    assert index["partitions"] and not index["children"], "Use a compact engineering stage"

    if fault == "range":
        index["partitions"].reverse()
    else:
        carrier = next(row for row in index["partitions"] if row["lane"] == "records")
        leaf = decode(carrier)
        row = leaf["rows"][0]
        if fault == "kind":
            assert row["artifact"]["kind"] == "artifact"
            row["artifact"]["kind"] = "assembly"
        else:
            row["slot"] += 1
        replace(carrier, leaf)

    replace(pointer, index)
    replace(bootstrap, boot)
    expected = tuple(entries.values())
    (root / "manifest.json").write_bytes(render_json(manifest_for_proof(proof, expected)))
    try:
        with open_directory(root) as directory:
            verify_staged_inventory(directory, proof_raw, expected)
    except ValueError as exc:
        want = "unordered or overlapping" if fault == "range" else "differs from proof"
        assert want in str(exc), (fault, exc)
        return
    raise AssertionError(f"Rehashed {fault} mutation admitted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("historical", type=Path)
    parser.add_argument("engineering", type=Path)
    parser.add_argument("diagnostic", type=Path)
    parser.add_argument("assembly", type=Path)
    args = parser.parse_args()
    modes = {key: verify_existing(getattr(args, key)) for key in
             ("historical", "engineering", "diagnostic", "assembly")}
    assert modes["historical"] == "reqspindle-generation-v1"
    assert all(modes[key] == "reqspindle-generation-v2" for key in modes if key != "historical")
    manifest = json.loads((args.assembly / "manifest.json").read_bytes())
    assert any(row["path"].startswith("parts/") for row in manifest["inventory"])
    with TemporaryDirectory(prefix="m4-stage-vectors-") as directory:
        for fault in ("range", "kind", "slot"):
            root = Path(directory) / fault
            shutil.copytree(args.engineering, root)
            mutate_stage(root, fault)
    print(json.dumps({"proof_readback": modes, "assembled_parts": sum(
        row["path"].startswith("parts/") for row in manifest["inventory"]),
        "rehashed_refusals": ["range", "kind", "slot"]}, sort_keys=True))


if __name__ == "__main__":
    main()
