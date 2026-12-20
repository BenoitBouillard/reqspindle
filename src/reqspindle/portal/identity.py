"""Canonical publishable generation proof and noncircular manifest identity."""

from hashlib import sha256
import json

from ..build_result import publication_decision
from ..report import render_json
from ..schema import portal_schema, validator
from .canonical import json_value
from .inventory import content_fingerprint

GENERATION_FILE = "generation.json"
HISTORICAL_DOMAIN = "reqspindle-generation-v1"
GENERATION_DOMAIN = "reqspindle-generation-v2"
FEDERATION_DOMAIN = "reqspindle-generation-v3"
DOCUMENT_DOMAIN = "reqspindle-generation-v4"
FEDERATED_DOCUMENT_DOMAIN = "reqspindle-generation-v5"
PROJECT_DOCUMENT_DOMAIN = "reqspindle-generation-v6"
FEDERATED_PROJECT_DOMAIN = "reqspindle-generation-v7"
ORDERED_FEDERATED_DOCUMENT_DOMAIN = "reqspindle-generation-v8"
ORDERED_FEDERATED_PROJECT_DOMAIN = "reqspindle-generation-v9"
ORDERED_DOMAINS = {8: ORDERED_FEDERATED_DOCUMENT_DOMAIN, 9: ORDERED_FEDERATED_PROJECT_DOMAIN}
PROOF_SCHEMAS = {
    HISTORICAL_DOMAIN: validator(portal_schema("identities-1")),
    GENERATION_DOMAIN: validator(portal_schema("identities-2")),
    FEDERATION_DOMAIN: validator(portal_schema("identities-3")),
    DOCUMENT_DOMAIN: validator(portal_schema("identities-4")),
    FEDERATED_DOCUMENT_DOMAIN: validator(portal_schema("identities-5")),
    PROJECT_DOCUMENT_DOMAIN: validator(portal_schema("identities-6")),
    FEDERATED_PROJECT_DOMAIN: validator(portal_schema("identities-7")),
    ORDERED_FEDERATED_DOCUMENT_DOMAIN: validator(portal_schema("identities-8")),
    ORDERED_FEDERATED_PROJECT_DOMAIN: validator(portal_schema("identities-9")),
}
# Proof domain by (document tier, federated): no documents, artifact tier (M3.4), project tier (M3.5).
DOMAINS = ((GENERATION_DOMAIN, FEDERATION_DOMAIN), (DOCUMENT_DOMAIN, FEDERATED_DOCUMENT_DOMAIN),
           (PROJECT_DOCUMENT_DOMAIN, FEDERATED_PROJECT_DOMAIN))


def validate_proof(proof):
    domain = proof.get("domain") if isinstance(proof, dict) else None
    if not isinstance(domain, str) or domain not in PROOF_SCHEMAS:
        raise ValueError("Unsupported generation proof domain")
    PROOF_SCHEMAS[domain].validate(proof)
    if domain in ORDERED_DOMAINS.values():
        semantic = proof["input"]
        if semantic["facts"]["federation"]["context"] != "federated-project":
            raise ValueError("Document source order requires a federated project")
        validate_document_source_order(semantic["documents"])


def validate_document_source_order(documents):
    order = documents["source_order"]
    sources = {row["source"] for row in documents["files"]}
    if len(order) < 2 or len(order) != len(sources) or set(order) != sources:
        raise ValueError("Document source order differs from document-bearing sources")

MANIFEST_SCHEMAS = {
    (False, False): ("0.1", validator(portal_schema("portal-manifest-0.1"))),
    (True, False): ("0.2", validator(portal_schema("portal-manifest-0.2"))),
    (False, True): ("0.3", validator(portal_schema("portal-manifest-0.3"))),
    (True, True): ("0.4", validator(portal_schema("portal-manifest-0.4"))),
}


def document_tier(documents):
    """0 without documents, 1 for the artifact tier, 2 when configurations declare documents."""
    return 0 if documents is None else 2 if "project" in documents else 1


def proof_documents(documents):
    """Bind each included document without its text, every reference fact and declarations."""
    bound = {"files": [{key: value for key, value in row.items() if key != "text"}
                       for row in documents["files"]],
             "references": documents["references"]}
    if "project" in documents:
        bound["project"] = documents["project"]
    if "source_order" in documents:
        bound["source_order"] = documents["source_order"]
    return bound


def route_for_artifact(identity: str) -> str:
    return f"artifacts/{sha256(identity.encode('utf-8')).hexdigest()}.html"


def route_for_document(source: str, path: str) -> str:
    """Deterministic page route for a document identity (source key, logical path)."""
    identity = json.dumps([source, path], ensure_ascii=False, separators=(",", ":"))
    return f"documents/{sha256(identity.encode('utf-8')).hexdigest()}.html"


def generation_proof(normalized, *, generator_version, assets=(), templates=()):
    """Project only renderable facts and exact input digests into the proof."""
    source = json_value(normalized)
    options = {key: value for key, value in source["portal_options"].items() if key != "output_dir"}
    mode = source["mode"]
    policy = options["publication.policy"]["value"]
    require_clean = options["publication.require_clean"]["value"]
    federation = source.get("federation")
    documents = source.get("documents")
    _, conditional = publication_decision(
        policy=policy, require_clean=require_clean, gate_requested=False,
        validation=source["evaluation"], mode=mode, cleanliness=source["provenance"]["cleanliness"],
        active=True, failed=False,
        committed_media=all(item["resource"]["provenance"] == "committed_match"
                            for item in source["resources"] if item["status"] == "included"),
        committed_documents=all(row["provenance"] == "committed_match"
                                for row in (documents or {}).get("files", ())),
        context=federation["context"] if federation else "standalone",
        collection_complete=federation["collection_complete"] if federation else None,
    )
    facts = {
        "validation": source["evaluation"],
        "provenance": source["provenance"],
        "diagnostics_visible": len(source["diagnostics"]),
        "projection_complete": True,
        "qualification": {
            "policy": policy, "require_clean": require_clean,
            "conditional_eligible": conditional["eligible"],
        },
    }
    if federation:
        facts["federation"] = federation
    resource_key = lambda record: (record["source"], record["path"])
    included = [item["resource"] for item in source["resources"] if item["status"] == "included"]
    omitted = [{key: value for key, value in item.items() if key != "status"}
               for item in source["resources"] if item["status"] == "omitted"]
    resource_keys = [resource_key(row) for row in [*included, *omitted]]
    if len(resource_keys) != len(set(resource_keys)):
        raise ValueError("Duplicate logical portal resource")
    proof = {
        "domain": ORDERED_DOMAINS.get(source["input_version"],
                                      DOMAINS[document_tier(documents)][bool(federation)]),
        "input": {
            **{name: source[name] for name in (
                "mode", "graph", "catalogue", "settings", "waivers", "results",
                "diagnostics", "diagnostic_scope", "waiver_usage",
                "coverage", "coverage_policy", "traceability_facts",
            )},
            "facts": facts,
            "options": options,
            "resources": sorted(included, key=resource_key),
            "omissions": sorted(omitted, key=resource_key),
            "generator_version": generator_version,
            "assets": [file.wire() for file in sorted(assets, key=lambda row: row.path)],
            "templates": [file.wire() for file in sorted(templates, key=lambda row: row.path)],
        },
    }
    if documents is not None:
        proof["input"]["documents"] = proof_documents(documents)
    validate_proof(proof)
    raw = render_json(proof)
    return proof, raw, sha256(raw).hexdigest()


def manifest_for_proof(proof, entries):
    """Describe the exact staged population without including the manifest itself."""
    exact_proof = render_json(proof)
    generation_id = sha256(exact_proof).hexdigest()
    rows = tuple(sorted(entries, key=lambda row: row.path))
    indexed_proof = next((entry for entry in rows if entry.path == GENERATION_FILE), None)
    if indexed_proof is None or (indexed_proof.size, indexed_proof.sha256) != (
        len(exact_proof), generation_id,
    ):
        raise ValueError("Canonical generation proof is missing from inventory")
    semantic = proof["input"]
    provenance = semantic["facts"]["provenance"]
    federation = semantic["facts"].get("federation")
    ownership = {"project_id": provenance["project_id"]}
    if ownership["project_id"] is None:
        project, sources = provenance["project"], provenance["sources"]
        ownership["project_key"] = {"project": project, "source": sources[0]["key"]} if (
            project is not None and sources
        ) else None
    documents = semantic.get("documents")
    manifest_version, schema = MANIFEST_SCHEMAS[bool(federation), documents is not None]
    manifest = {
        "manifest_version": manifest_version, "kind": "reqspindle_portal",
        "generator_version": semantic["generator_version"], "generation_id": generation_id,
        "content_fingerprint": content_fingerprint(rows), "ownership": ownership,
        "provenance": provenance, "inventory": [row.wire() for row in rows],
        "generation_proof": GENERATION_FILE, "resources": semantic["resources"],
    }
    if federation:
        manifest["context"] = federation["context"]
    if documents is not None:
        manifest["documents"] = documents["files"]
    schema.validate(manifest)
    return manifest
