"""Committed facts shared by evaluation stages and report restitution."""

from dataclasses import dataclass, field
from typing import Literal

from .coverage import RequirementCoverage, compute_coverage
from .report import DOCUMENT_MESSAGES, FEDERATION_MESSAGES, MESSAGES, OPERATIONAL, render_json

WaiverKey = tuple[str, str, str | None, str | None]


@dataclass(frozen=True)
class ResolvedConfiguration:
    project: str
    source: dict
    includes: list
    bytes_used: int
    settings: list
    waivers: list
    documents: tuple | None = None


@dataclass(frozen=True)
class DiscoveryOutcome:
    status: Literal["usable", "rejected", "failure"]
    paths: tuple[str, ...] = ()


@dataclass(frozen=True)
class EvaluationSnapshot:
    configuration: ResolvedConfiguration | None
    provenance: dict | None
    files: int
    artifacts: int
    integrity: str
    graph: dict | None
    policy_results: list | None
    diagnostics: tuple
    errors: int
    warnings: int
    infos: int
    waived: int
    operational: bool
    diagnostic_contexts: tuple[tuple[int, str | None], ...] = ()
    matched_waivers: frozenset[WaiverKey] = frozenset()
    coverage: dict[str, RequirementCoverage] | None = None
    coverage_policy: tuple | None = None
    coverage_waiver_usage: tuple | None = None
    federation: object | None = None
    documents: object | None = None


@dataclass
class Evaluation:
    configuration: ResolvedConfiguration | None = None
    provenance: dict | None = None
    files: int = 0
    artifacts: int = 0
    integrity: str = "not_evaluated"
    graph: dict | None = None
    policy_results: list | None = None
    diagnostics: list = field(default_factory=list)
    capture_portal: bool = False
    diagnostic_contexts: dict[int, str | None] = field(default_factory=dict)
    matched_waivers: set[WaiverKey] = field(default_factory=set)
    coverage: dict[str, RequirementCoverage] | None = None
    coverage_policy: tuple | None = None
    coverage_waiver_usage: tuple | None = None
    federation: object | None = None
    documents: object | None = None

    def add(self, code, loc=None, artifact_id=None, related=(), *,
            severity="error", **details):
        related = list(related)
        item = {
            "code": code, "severity": severity,
            "message": (MESSAGES.get(code) or FEDERATION_MESSAGES.get(code)
                        or DOCUMENT_MESSAGES[code]),
            "artifact_id": artifact_id, "location": loc, "related_locations": related,
            "related_location_count": len(related), "details_complete": True,
            **details,
        }
        if code in OPERATIONAL and loc and len(render_json(item)) - 1 > 65_536:
            item["location"] = None
        self.diagnostics.append(item)

    def snapshot(self):
        # The committed diagnostic ledger is also the source of exact counts.
        # Deriving them from the same ledger avoids a second mutable commit.
        counts = dict.fromkeys(("error", "warning", "info", "waived"), 0)
        operational = False
        for item in self.diagnostics:
            bucket = "waived" if item.get("outcome") == "waived" else item["severity"]
            counts[bucket] += 1
            operational |= item["code"] in OPERATIONAL
        return EvaluationSnapshot(
            self.configuration, self.provenance, self.files, self.artifacts,
            self.integrity, self.graph, self.policy_results, tuple(self.diagnostics),
            counts["error"], counts["warning"], counts["info"], counts["waived"],
            operational, tuple(self.diagnostic_contexts.items()), frozenset(self.matched_waivers),
            self.coverage, self.coverage_policy, self.coverage_waiver_usage,
            self.federation, self.documents,
        )


def evaluate_stages(run, root, resolve_configuration, inspect_source, discover_paths,
                    collect_graph, check_cycles, evaluate_policies):
    """Advance the run only through successfully completed prerequisites."""
    try:
        run.configuration = resolve_configuration(root, run)
    except Exception:
        run.add("INTERNAL_FAILURE")
        return
    if run.configuration is not None:
        evaluate_resolved_stages(run, root, inspect_source, discover_paths,
                                 collect_graph, check_cycles, evaluate_policies)


def evaluate_resolved_stages(run, root, inspect_source, discover_paths,
                             collect_graph, check_cycles, evaluate_policies):
    """Run the engineering pipeline against already established settings."""
    try:
        inspection = inspect_source(root, run)
        if inspection is None:
            return
        run.provenance, git = inspection
        discovery = discover_paths(root, run, git)
        if discovery.status != "usable":
            return
        graph = collect_graph(root, discovery.paths, run)
        if graph is None or run.integrity == "invalid":
            return
        parents_first = check_cycles(graph, run)
        if run.integrity == "invalid":
            return
        run.integrity, run.graph = "valid", graph
        facts = compute_coverage(graph, parents_first)
        results, ledger, usage = evaluate_policies(graph, run, facts)
        run.policy_results = results
        run.coverage, run.coverage_policy, run.coverage_waiver_usage = facts, ledger, usage
        from .documents import evaluate_documents
        key = run.provenance["key"]
        run.documents = evaluate_documents(run, graph, {key: root},
                                           declarations={key: getattr(run.configuration, "documents", None)})
    except Exception:
        run.add("INTERNAL_FAILURE")
