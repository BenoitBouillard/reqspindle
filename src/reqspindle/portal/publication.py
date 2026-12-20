"""Verify trusted federated publication records without activating a stage."""

from dataclasses import dataclass
from hashlib import sha256

from ..build_result import publication_decision
from ..configuration import CONFIG_PATH
from ..filesystem import FILE_LIMIT, read_input
from ..schema import VERSIONED_SCHEMAS, validator
from .canonical import json_value, read_json
from .identity import (FEDERATED_DOCUMENT_DOMAIN, FEDERATED_PROJECT_DOMAIN, FEDERATION_DOMAIN, GENERATION_FILE,
                       ORDERED_FEDERATED_DOCUMENT_DOMAIN, ORDERED_FEDERATED_PROJECT_DOMAIN, validate_proof)
from .inventory import MANIFEST, MAX_TREE_BYTES, InventoryEntry
from .stage_verification import verify_staged_inventory


@dataclass(frozen=True)
class AcceptedBaseline:
    """Acceptance facts supplied by the trusted publication caller."""

    generation_id: str
    manifest_digest: str


@dataclass(frozen=True)
class PublicationAuthorization:
    """Separate authorization for the verified payload and intended delivery."""

    baseline: AcceptedBaseline
    config_sha256: str
    tool_version: str
    sources: tuple[tuple[str, str, str | None, str], ...]
    resources: tuple[tuple[str, str, str], ...]
    audience: str
    destination: str


def verify_federated_publication(stage, configuration_root, build, acceptance, authorization,
                                 *, audience, destination):
    """Read back the stage and match it to externally trusted approval records."""
    if not isinstance(acceptance, AcceptedBaseline) or not isinstance(authorization, PublicationAuthorization):
        raise ValueError("Both trusted acceptance and publication authorization are required")
    if (authorization.baseline != acceptance or not audience or not destination
            or (audience, destination) != (authorization.audience, authorization.destination)):
        raise ValueError("Publication authorization does not cover this baseline or delivery")

    if build.get("build_version") not in ("0.3", "0.5", "0.7"):
        raise ValueError("Official federation publication requires a federated build result")
    validator(VERSIONED_SCHEMAS["build-result", build["build_version"]]).validate(build)
    digest = sha256(read_input(configuration_root, CONFIG_PATH, FILE_LIMIT)).hexdigest()
    if digest != authorization.config_sha256 or digest != build["federation_config_sha256"]:
        raise ValueError("Federation configuration differs from the authorized bytes")
    proof_raw = read_input(stage, GENERATION_FILE, MAX_TREE_BYTES, file_limit=MAX_TREE_BYTES)
    manifest_raw = read_input(stage, MANIFEST, MAX_TREE_BYTES, file_limit=MAX_TREE_BYTES)
    proof, manifest = (json_value(read_json(raw)) for raw in (proof_raw, manifest_raw))
    validate_proof(proof)
    if proof["domain"] not in {
        "0.3": (FEDERATION_DOMAIN,),
        "0.5": (FEDERATED_DOCUMENT_DOMAIN, ORDERED_FEDERATED_DOCUMENT_DOMAIN),
        "0.7": (FEDERATED_PROJECT_DOMAIN, ORDERED_FEDERATED_PROJECT_DOMAIN),
    }[build["build_version"]]:
        raise ValueError("Official federation publication requires a federated proof")
    semantic = proof["input"]
    facts = semantic["facts"]
    provenance = facts["provenance"]
    federation = facts["federation"]
    if (federation["context"] != "federated-project" or not federation["collection_complete"]
            or build["context"] != federation["context"] or build["collection_complete"] is not True
            or not provenance["sources"] or provenance["sources"] != build["sources"]
            or any(source["commit"] is None or source["outcome"] != "complete"
                   or source["workspace"] != "clean" for source in provenance["sources"])):
        raise ValueError("Publication requires a complete, known-clean federation")
    sources = tuple((source["key"], source["commit"], source["branch"], source["workspace"])
                    for source in provenance["sources"])
    resources = tuple((row["source"], row["path"], row["sha256"]) for row in semantic["resources"])
    if (sources != authorization.sources or resources != authorization.resources
            or semantic["generator_version"] != authorization.tool_version
            or build["tool_version"] != authorization.tool_version):
        raise ValueError("Tool, source or resource identity differs from publication authorization")

    options = semantic["options"]
    _, decision = publication_decision(
        policy=options["publication.policy"]["value"], require_clean=options["publication.require_clean"]["value"],
        gate_requested=True, validation=facts["validation"], mode=semantic["mode"],
        cleanliness=provenance["cleanliness"], active=True, failed=False,
        committed_media=all(resource["provenance"] == "committed_match" for resource in semantic["resources"]),
        committed_documents=all(row["provenance"] == "committed_match"
                                for row in semantic.get("documents", {}).get("files", ())),
        context=federation["context"], collection_complete=federation["collection_complete"],
    )
    if not decision["eligible"] or not build["publication"]["eligible"] or build["generation"]["status"] != "verified":
        raise ValueError("Generation does not satisfy the technical publication gate")
    entries = tuple(InventoryEntry(**row) for row in manifest["inventory"])
    verified = verify_staged_inventory(stage, proof_raw, entries)
    if (sha256(proof_raw).hexdigest() != acceptance.generation_id
            or verified.manifest_digest != acceptance.manifest_digest
            or verified.manifest_digest != build["generation"]["manifest_digest"]
            or verified.content_fingerprint != build["generation"]["content_fingerprint"]):
        raise ValueError("Verified payload differs from accepted publication evidence")
    return verified
