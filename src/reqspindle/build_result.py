"""Committed operational state for one portal build."""

from dataclasses import dataclass, field
from importlib.metadata import version
from typing import Literal

from .schema import portal_schema, validator

STAGES = (
    "configuration", "portal_options", "engineering_configuration", "destination_authorization",
    "evaluation", "restitution", "resources", "staging", "activation", "eligibility",
)
RESULT_SCHEMA = validator(portal_schema("build-result-0.1"))
VALIDATION_KEYS = (
    "exit_code", "integrity", "evaluation_complete", "policy_compliance",
    "graph_available", "summary", "restitution",
)
DIAGNOSTICS = {
    "PORTAL_CONFIG_INVALID": "The project or invocation portal options are invalid.",
    "OUTPUT_DESTINATION_REJECTED": "The output destination could not be authorized.",
    "OUTPUT_RECOVERY_REQUIRED": "An output transaction requires verified recovery.",
    "RESOURCE_COLLECTION_FAILED": "Authorized portal resources could not be collected.",
    "PORTAL_INPUT_INVALID": "The normalized portal input is inconsistent.",
    "GENERATION_FAILED": "The portal could not be generated and verified.",
    "ACTIVATION_FAILED": "The verified staged portal could not complete activation.",
    "BUILD_RESULT_FAILED": "The build result could not be delivered normally.",
    "INTERNAL_BUILD_FAILURE": "The build could not complete.",
}


@dataclass(frozen=True)
class VerifiedStage:
    mode: Literal["engineering", "diagnostic_only"]
    content_fingerprint: str
    manifest_digest: str


@dataclass(frozen=True)
class DestinationResult:
    state: Literal["unchanged", "activated", "restored", "recovery_required", "unknown"]
    active_generation_verified: bool | None


@dataclass
class BuildFacts:
    gate_requested: bool
    stages: dict = field(default_factory=lambda: dict.fromkeys(STAGES, "not_run"))
    settings: dict | None = None
    validation: dict = field(default_factory=lambda: {
        "status": "not_run", **dict.fromkeys(VALIDATION_KEYS),
    })
    generation: VerifiedStage | None = None
    destination: DestinationResult = DestinationResult("unchanged", False)
    provenance: dict = field(default_factory=lambda: {
        "project": None, "project_id": None, "sources": None, "cleanliness": "unknown",
    })
    engineering: list | None = None
    portal: list = field(default_factory=list)
    failed: bool = False

    def settle(self, stage, disposition):
        if self.stages[stage] != "not_run":
            raise ValueError(f"Build stage already settled: {stage}")
        self.stages[stage] = disposition

    def fail(self, stage, code, disposition="failed"):
        self.settle(stage, disposition)
        self.portal.append(diagnostic(stage, code))
        self.failed = True

    def retain_validation(self, code, report):
        project_id = self.provenance["project_id"]
        self.provenance = {
            "project": report["project"], "project_id": project_id, "sources": report["sources"],
            "cleanliness": report["sources"][0]["workspace"] if report["sources"] else "unknown",
        }
        self.validation = {
            "status": report["status"], "exit_code": code, "integrity": report["integrity"],
            "evaluation_complete": report["evaluation_complete"],
            "policy_compliance": report["policy_compliance"],
            "graph_available": report["graph"] is not None, "summary": report["summary"],
            "restitution": {key: report[key] for key in ("diagnostic_counts", "diagnostics_complete")},
        }
        self.engineering = report["diagnostics"]


def diagnostic(stage, code):
    return {"code": code, "severity": "error", "stage": stage, "message": DIAGNOSTICS[code]}


def publication_decision(*, policy, require_clean, gate_requested, validation, mode,
                         cleanliness, active, failed):
    reasons = []
    if failed:
        reasons.append("BUILD_FAILURE")
    if not active:
        reasons.append("NO_VERIFIED_ACTIVATION")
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

    exit_code = 2 if failed else int(gate_requested and bool(reasons))
    publication = {
        "policy": policy, "require_clean": require_clean, "gate_requested": gate_requested,
        "eligible": not reasons, "reasons": sorted(reasons),
    }
    return exit_code, publication


def make_result(facts: BuildFacts, recovery=False):
    mode = facts.generation.mode if facts.generation else None
    policy = facts.settings["publication.policy"]["value"] if facts.settings else None
    require_clean = facts.settings["publication.require_clean"]["value"] if facts.settings else None
    exit_code, publication = publication_decision(
        policy=policy, require_clean=require_clean, gate_requested=facts.gate_requested,
        validation=facts.validation, mode=mode, cleanliness=facts.provenance["cleanliness"],
        active=facts.destination.active_generation_verified is True, failed=facts.failed or recovery,
    )
    portal = facts.portal
    if recovery:
        portal = [*portal, diagnostic("eligibility", "BUILD_RESULT_FAILED")]
    result = {
        "build_version": "0.1", "tool_version": version("reqspindle"),
        "status": ("success", "gate_rejected", "failure")[exit_code], "exit_code": exit_code,
        "stages": facts.stages, "settings": facts.settings, "validation": facts.validation,
        "provenance": facts.provenance,
        "generation": {
            "status": "verified" if facts.generation else
            ("failed" if facts.stages["staging"] == "failed" else "not_run"),
            "mode": mode,
            "content_fingerprint": facts.generation.content_fingerprint if facts.generation else None,
            "manifest_digest": facts.generation.manifest_digest if facts.generation else None,
        },
        "destination": {
            "state": facts.destination.state,
            "active_generation_verified": facts.destination.active_generation_verified,
        },
        "diagnostics": {"engineering": facts.engineering, "portal": portal},
        "publication": publication,
    }
    validate_result(result, exit_code)
    return exit_code, result


def validate_result(result, process_exit):
    """Replay terminal consistency before transport or consumer eligibility checks."""
    RESULT_SCHEMA.validate(result)
    stages = result["stages"]
    validation = result["validation"]
    provenance = result["provenance"]
    generation = result["generation"]
    destination = result["destination"]
    publication = result["publication"]
    settings = result["settings"]
    diagnostics = result["diagnostics"]
    active = destination["active_generation_verified"] is True
    failed = result["status"] == "failure"

    def need(condition, reason):
        if not condition:
            raise ValueError(f"Inconsistent build result: {reason}")

    prerequisites = (
        ("portal_options", "configuration"),
        ("engineering_configuration", "portal_options"),
        ("destination_authorization", "portal_options"),
        ("evaluation", "destination_authorization"),
        ("evaluation", "engineering_configuration"),
        ("resources", "evaluation"), ("resources", "restitution"),
        ("staging", "destination_authorization"), ("staging", "restitution"),
        ("activation", "staging"),
    )
    for stage, required in prerequisites:
        need(stages[stage] == "not_run" or stages[required] == "completed", f"{stage} prerequisites")
    if stages["destination_authorization"] != "not_run":
        need(stages["engineering_configuration"] in {"completed", "rejected"},
             "destination needs settled engineering configuration")
    if stages["restitution"] != "not_run":
        need(stages["evaluation"] != "not_run" or stages["configuration"] in {"failed", "rejected"}
             or stages["engineering_configuration"] in {"failed", "rejected"},
             "restitution needs an established outcome")

    need((settings is not None) == (stages["portal_options"] == "completed"), "option availability")
    if settings is not None:
        need(publication["policy"] == settings["publication.policy"]["value"]
             and publication["require_clean"] == settings["publication.require_clean"]["value"]
             and provenance["project_id"] == settings["project_id"]["value"], "option projection")
    else:
        need(publication["policy"] is None and publication["require_clean"] is None
             and provenance["project_id"] is None, "unestablished settings")

    exits = {"not_run": None, "success": 0, "invalid": 1, "failure": 2}
    need(validation["exit_code"] == exits[validation["status"]], "validation exit and status")
    if validation["status"] == "not_run":
        need(all(validation[key] is None for key in VALIDATION_KEYS), "unestablished validation")
    if validation["restitution"] is None:
        need(diagnostics["engineering"] is None, "unestablished diagnostic records")
    else:
        counts = validation["restitution"]["diagnostic_counts"]
        need(diagnostics["engineering"] is not None
             and counts["exported"] == len(diagnostics["engineering"])
             and counts["detected"] == counts["exported"] + counts["omitted"]
             and validation["restitution"]["diagnostics_complete"] == (counts["omitted"] == 0),
             "diagnostic restitution counts")

    if stages["resources"] != "not_run":
        need(validation["evaluation_complete"] is True and validation["graph_available"] is True
             and validation["integrity"] == "valid", "resource admission needs engineering data")
    if stages["staging"] != "not_run":
        need(validation["status"] in {"success", "invalid"} and (
             stages["evaluation"] == "completed" or stages["engineering_configuration"] == "rejected"
        ), "staging needs normal validation or D52")
        need(not validation["evaluation_complete"] or stages["resources"] == "completed",
             "engineering staging needs settled resources")

    staged = generation["status"] == "verified"
    need(staged == (stages["staging"] == "completed"), "staging identity availability")
    identity_keys = ("mode", "content_fingerprint", "manifest_digest")
    engineering = validation["evaluation_complete"] is True and validation["graph_available"] is True
    if staged:
        need(all(generation[key] is not None for key in identity_keys)
             and (generation["mode"] == "engineering") == engineering,
             "generation identity and mode")
    else:
        need(all(generation[key] is None for key in identity_keys), "unverified identity")
    if active:
        need(staged and stages["activation"] != "not_run"
             and destination["state"] in {"activated", "recovery_required"}, "active generation")
    if stages["activation"] == "completed" or destination["state"] == "activated":
        need(active and destination["state"] == "activated", "completed activation")

    if stages["engineering_configuration"] == "rejected":
        expected = {
            "status": "invalid", "exit_code": 1, "integrity": "not_evaluated",
            "policy_compliance": "not_evaluated", "evaluation_complete": False,
            "graph_available": False,
        }
        need(all(validation[key] == value for key, value in expected.items())
             and provenance["sources"] == [] and provenance["project"] is None
             and provenance["cleanliness"] == "unknown"
             and stages["evaluation"] == stages["resources"] == "not_run", "D52 validation facts")
    if not failed:
        terminal = {stage for stage, status in stages.items() if status in {"failed", "rejected"}}
        need(stages["activation"] == stages["eligibility"] == "completed"
             and terminal in (set(), {"engineering_configuration"}), "normal terminal lanes")
    elif stages["activation"] == "completed":
        need(any(row["code"] == "BUILD_RESULT_FAILED" for row in diagnostics["portal"]),
             "post-activation result failure")

    expected_exit, expected_publication = publication_decision(
        policy=publication["policy"], require_clean=publication["require_clean"],
        gate_requested=publication["gate_requested"], validation=validation,
        mode=generation["mode"], cleanliness=provenance["cleanliness"], active=active, failed=failed,
    )
    need(expected_exit == process_exit == result["exit_code"]
         and result["status"] == ("success", "gate_rejected", "failure")[expected_exit]
         and publication == expected_publication, "publication and process exit")
