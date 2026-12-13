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
from reqspindle.report import render_json


def check_gate(exit_code, report):
    generation = report["generation"]
    publication = report["publication"]
    validation = report["validation"]
    if (not isinstance(generation, dict)
            or set(generation) != {"content_fingerprint", "manifest_digest", "mode", "status"}
            or not isinstance(publication, dict)
            or set(publication) != {"eligible", "gate_requested", "policy", "reasons", "require_clean"}):
        raise ValueError("Invalid build generation or publication result")
    if (not isinstance(validation, dict)
            or set(validation) != {"status", "exit_code", "integrity", "policy_compliance",
                                   "evaluation_complete", "graph_available", "workspace", "summary",
                                   "diagnostic_counts", "diagnostics_complete"}):
        raise ValueError("Invalid build validation result")
    if (exit_code != 0 or type(report["exit_code"]) is not int or report["exit_code"] != 0
            or report["status"] != "success" or generation["status"] != "verified"
            or publication["gate_requested"] is not True or publication["eligible"] is not True
            or type(publication["require_clean"]) is not bool or publication["reasons"] != []
            or publication["policy"] not in ("validated", "integrity_valid", "diagnostic_allowed")):
        raise ValueError("Build did not pass the explicit publication gate")

    code = validation["exit_code"]
    mode = generation["mode"]
    engineering = mode == "engineering"
    if (type(code) is not int or (validation["status"], code) not in (("success", 0), ("invalid", 1))
            or mode not in ("engineering", "diagnostic_only")
            or validation["evaluation_complete"] is not engineering
            or validation["graph_available"] is not engineering
            or validation["integrity"] not in (("valid",) if engineering else ("invalid", "not_evaluated"))
            or validation["policy_compliance"] not in (
                ("compliant", "compliant_with_waivers", "non_compliant") if engineering else ("not_evaluated",)
            )
            or (not engineering and code == 0)
            or validation["workspace"] not in ("clean", "dirty", "unknown")
            or type(validation["diagnostics_complete"]) is not bool):
        raise ValueError("Contradictory build validation result")

    summary = validation["summary"]
    counts = validation["diagnostic_counts"]
    if (not isinstance(summary, dict)
            or set(summary) != {"files", "artifacts", "errors", "warnings", "infos", "waived"}
            or not isinstance(counts, dict) or set(counts) != {"detected", "exported", "omitted"}
            or any(type(n) is not int or n < 0 for n in (*summary.values(), *counts.values()))):
        raise ValueError("Invalid validation summary or diagnostic counts")
    if (code != int(summary["errors"] > 0)
            or (engineering and code == 1 and validation["policy_compliance"] != "non_compliant")
            or counts["detected"] != sum(summary[k] for k in ("errors", "warnings", "infos", "waived"))
            or counts["detected"] != counts["exported"] + counts["omitted"]
            or validation["diagnostics_complete"] != (counts["omitted"] == 0)):
        raise ValueError("Contradictory validation summary or diagnostic counts")

    if ((publication["require_clean"] and validation["workspace"] != "clean")
            or (publication["policy"] == "validated" and code != 0)
            or (publication["policy"] == "integrity_valid" and not engineering)):
        raise ValueError("Validation does not satisfy the publication gate")


def check_proof(report, proof):
    generation = proof["input"]
    facts = generation["facts"]
    expected = dict(facts["validation"])
    expected.update(expected.pop("restitution"))
    expected["workspace"] = facts["provenance"]["cleanliness"]
    if render_json(report["validation"]) != render_json(expected):
        raise ValueError("Validation facts differ from the verified generation")
    if render_json(report["diagnostics"]["engineering"]) != render_json(generation["diagnostics"]):
        raise ValueError("Selected diagnostics differ from the verified generation")
    publication = report["publication"]
    qualification = facts["qualification"]
    if (report["generation"]["mode"] != generation["mode"]
            or publication["policy"] != qualification["policy"]
            or publication["require_clean"] is not qualification["require_clean"]
            or qualification["conditional_eligible"] is not True):
        raise ValueError("Publication facts differ from the verified generation")


def verify(exit_code: int, result: Path, output: Path, *, source_revision=None, wheel=None):
    report = json_value(read_json(result.read_bytes()))
    if (not isinstance(report, dict) or set(report) != {"build_version", "diagnostics", "exit_code", "generation",
                         "publication", "status", "tool_version", "validation"}
            or report["build_version"] != "0.1"):
        raise ValueError("Invalid build result envelope")
    generation = report["generation"]
    publication = report["publication"]
    check_gate(exit_code, report)
    diagnostics = report["diagnostics"]
    if (not isinstance(diagnostics, dict) or set(diagnostics) != {"engineering", "portal"}
            or not all(isinstance(items, list) for items in diagnostics.values())):
        raise ValueError("Invalid build diagnostics")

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
    check_proof(report, json_value(read_json(proof)))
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
