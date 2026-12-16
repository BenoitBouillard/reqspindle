"""Reduced build result and publication decision."""

from dataclasses import dataclass
from importlib.metadata import version


@dataclass(frozen=True)
class VerifiedGeneration:
    mode: str
    content_fingerprint: str
    manifest_digest: str
    committed_media: bool = True
    committed_documents: bool = True


# (standalone, federated) build-result version for the report contract of the run.
BUILD_VERSIONS = {"0.5": ("0.4", "0.5"), "0.6": ("0.4", "0.5"), "0.7": ("0.6", "0.7"), "0.8": ("0.6", "0.7")}
VALIDATION_FIELDS = ("status", "integrity", "policy_compliance", "evaluation_complete",
                     "summary", "diagnostic_counts", "diagnostics_complete")
MESSAGES = {
    "PORTAL_CONFIG_INVALID": "The project or invocation portal options are invalid.",
    "OUTPUT_DESTINATION_REJECTED": "The output destination could not be authorized.",
    "GENERATION_FAILED": "The portal could not be generated and verified.",
    "BUILD_RESULT_FAILED": "The build result could not be delivered normally.",
    "INTERNAL_BUILD_FAILURE": "The build could not complete.",
}


def diagnostic(code):
    return {"code": code, "severity": "error", "message": MESSAGES[code]}


def publication_decision(*, policy, require_clean, gate_requested, validation, mode,
                         cleanliness, active, failed, committed_media=True,
                         committed_documents=True, context="standalone", collection_complete=None):
    reasons = []
    if failed:
        reasons.append("BUILD_FAILURE")
    if not active:
        reasons.append("NO_VERIFIED_GENERATION")
    if policy is None:
        reasons.append("POLICY_NOT_ESTABLISHED")
    elif active:
        if policy == "validated" and validation["exit_code"] != 0:
            reasons.append("VALIDATION_NOT_SUCCESS")
        elif policy == "integrity_valid" and not (
            mode == "engineering" and validation["integrity"] == "valid"
            and validation["evaluation_complete"]
        ):
            reasons.append("INTEGRITY_NOT_VALID")
        elif policy == "diagnostic_allowed" and mode not in {"engineering", "diagnostic_only"}:
            reasons.append("MODE_NOT_ALLOWED")
        if require_clean and cleanliness != "clean":
            reasons.append("CLEAN_REQUIRED_DIRTY" if cleanliness == "dirty" else "CLEAN_REQUIRED_UNKNOWN")

        if not committed_media:
            reasons.append("MEDIA_NOT_COMMITTED")
        if not committed_documents:
            reasons.append("DOCUMENT_NOT_COMMITTED")
        if context == "federated-source":
            reasons.append("SOURCE_LOCAL_SCOPE")
        elif context == "federated-project":
            if not collection_complete:
                reasons.append("COLLECTION_INCOMPLETE")
            if cleanliness != "clean" and not require_clean:
                reasons.append("CLEAN_REQUIRED_DIRTY" if cleanliness == "dirty" else "CLEAN_REQUIRED_UNKNOWN")

    exit_code = 2 if failed else int(gate_requested and bool(reasons))
    publication = {
        "policy": policy, "require_clean": require_clean, "gate_requested": gate_requested,
        "eligible": not reasons, "reasons": sorted(reasons),
    }
    return exit_code, publication



def make_result(*, settings, report, validation_exit, generation, generation_started,
                gate_requested, portal, recovery=False, context="standalone", config_digest=None):
    states = {source["workspace"] for source in report["sources"]} if report else set()
    workspace = "dirty" if "dirty" in states else "clean" if states == {"clean"} else "unknown"
    complete = report.get("collection_complete") if report else None
    validation = {key: report[key] if report else None for key in VALIDATION_FIELDS}
    if not report:
        validation["status"] = "not_run"
    validation.update(exit_code=validation_exit, graph_available=report["graph"] is not None
                      if report else None, workspace=workspace)
    mode = generation.mode if generation else None
    code, publication = publication_decision(
        policy=settings["publication.policy"]["value"] if settings else None,
        require_clean=settings["publication.require_clean"]["value"] if settings else None,
        gate_requested=gate_requested, validation=validation, mode=mode,
        cleanliness=workspace, active=generation is not None, failed=generation is None or recovery,
        committed_media=generation.committed_media if generation else True,
        committed_documents=generation.committed_documents if generation else True,
        context=context, collection_complete=complete,
    )
    return code, {
        # Document-aware runs (RSP-ADR-014) use the successor build-result contracts;
        # project-document runs (M3.5 C5) use their own successors.
        "build_version": BUILD_VERSIONS.get(report and report["report_version"], ("0.2", "0.3"))[
            context != "standalone"],
        "tool_version": version("reqspindle"),
        "status": ("success", "gate_rejected", "failure")[code], "exit_code": code,
        "validation": validation,
        "generation": {
            "status": "verified" if generation else "failed" if generation_started else "not_run",
            "mode": mode, "manifest_digest": generation.manifest_digest if generation else None,
            "content_fingerprint": generation.content_fingerprint if generation else None,
        },
        "publication": publication,
        "diagnostics": {"engineering": report["diagnostics"] if report else None,
                        "portal": [*portal, diagnostic("BUILD_RESULT_FAILED")] if recovery else portal},
        **({} if context == "standalone" else {
            "context": context, "sources": report["sources"] if report else [],
            "collection_complete": complete, "federation_config_sha256": config_digest,
        }),
    }


def render_text(result):
    lines = [f'Build: {result["status"]}', f'Validation: {result["validation"]["status"]}',
             f'Generation: {result["generation"]["status"]}',
             f'Publication eligible: {"yes" if result["publication"]["eligible"] else "no"}']
    lines.extend(result["publication"]["reasons"])
    for item in [*(result["diagnostics"]["engineering"] or ()), *result["diagnostics"]["portal"]]:
        lines.append(f'{item["severity"]} {item["code"]}: {item["message"]}')
    return ("\n".join(lines) + "\n").encode()


def encode_result(result):
    from .report import render_json
    from .schema import VERSIONED_SCHEMAS, validator

    if result["build_version"] in ("0.3", "0.4", "0.5", "0.6", "0.7"):
        validator(VERSIONED_SCHEMAS["build-result", result["build_version"]]).validate(result)
    return render_json(result)
