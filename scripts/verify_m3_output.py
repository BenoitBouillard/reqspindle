"""RSP-TST-064 consumer gate for a completed engineering build."""

from hashlib import sha256
from pathlib import Path
import sys

from reqspindle.filesystem import open_directory
from reqspindle.portal.canonical import json_value, read_json
from reqspindle.portal.inventory import InventoryEntry, MANIFEST
from reqspindle.portal.stage_verification import verify_staged_inventory


def verify(exit_code: int, result: Path, output: Path):
    report = json_value(read_json(result.read_bytes()))
    generation = report["generation"]
    publication = report["publication"]
    if (exit_code != 0 or report["exit_code"] != 0 or report["status"] != "success"
            or generation["status"] != "verified" or not publication["gate_requested"]
            or not publication["eligible"]):
        raise ValueError("Build did not pass the explicit publication gate")

    with open_directory(output.absolute()) as directory:
        with directory.file(MANIFEST) as (stream, _):
            manifest_bytes = stream.read()
        if sha256(manifest_bytes).hexdigest() != generation["manifest_digest"]:
            raise ValueError("Manifest digest differs from the build result")
        manifest = json_value(read_json(manifest_bytes))
        entries = tuple(InventoryEntry(**row) for row in manifest["inventory"])
        with directory.file("generation.json") as (stream, _):
            proof = stream.read()
        verified = verify_staged_inventory(directory, proof, entries)
    if (verified.content_fingerprint != generation["content_fingerprint"]
            or verified.manifest_digest != generation["manifest_digest"]):
        raise ValueError("Verified inventory differs from the build result")
    return verified


if __name__ == "__main__":
    try:
        verify(int(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SystemExit(str(error)) from error
