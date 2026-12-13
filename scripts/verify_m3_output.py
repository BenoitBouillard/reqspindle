"""RSP-TST-064 consumer gate for a completed engineering build."""

from argparse import ArgumentParser
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

from reqspindle.filesystem import open_directory
from reqspindle.portal.canonical import json_value, read_json
from reqspindle.portal.inventory import InventoryEntry, MANIFEST
from reqspindle.portal.stage_verification import verify_staged_inventory


def verify(exit_code: int, result: Path, output: Path, *, source_revision=None, wheel=None):
    report = json_value(read_json(result.read_bytes()))
    if (set(report) != {"build_version", "diagnostics", "exit_code", "generation",
                         "publication", "status", "tool_version", "validation"}
            or report["build_version"] != "0.1"):
        raise ValueError("Invalid build result envelope")
    generation = report["generation"]
    publication = report["publication"]
    if (set(generation) != {"content_fingerprint", "manifest_digest", "mode", "status"}
            or set(publication) != {"eligible", "gate_requested", "policy", "reasons", "require_clean"}):
        raise ValueError("Invalid build generation or publication result")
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
    if source_revision is None:
        return verified

    generator_version = version("reqspindle")
    if report["tool_version"] != generator_version or manifest["generator_version"] != generator_version:
        raise ValueError("Generator version differs from the installed package")
    provenance = manifest["provenance"]
    sources = provenance["sources"]
    if (provenance["cleanliness"] != "clean" or len(sources) != 1
            or sources[0]["workspace"] != "clean" or sources[0]["commit"] != source_revision):
        raise ValueError("Portal provenance differs from the clean baseline revision")
    if (generation["mode"] != "engineering" or manifest["kind"] != "reqspindle_portal"
            or publication != {"eligible": True, "gate_requested": True, "policy": "validated",
                               "reasons": [], "require_clean": True}
            or report["validation"]["status"] != "success"
            or report["validation"]["workspace"] != "clean"):
        raise ValueError("Baseline review requires clean, validated engineering output")

    return {
        "source_revision": source_revision,
        "generator_version": generator_version,
        "wheel_sha256": sha256(wheel.read_bytes()).hexdigest(),
        "manifest_sha256": verified.manifest_digest,
        "content_fingerprint": verified.content_fingerprint,
        "resources": manifest["resources"],
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("exit_code", type=int)
    parser.add_argument("result", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source-revision")
    parser.add_argument("--wheel", type=Path)
    args = parser.parse_args()
    if (args.source_revision is None) != (args.wheel is None):
        parser.error("--source-revision and --wheel must be supplied together")
    try:
        evidence = verify(args.exit_code, args.result, args.output,
                          source_revision=args.source_revision, wheel=args.wheel)
        if args.source_revision is not None:
            print(json.dumps(evidence, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SystemExit(str(error)) from error
