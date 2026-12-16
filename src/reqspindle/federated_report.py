"""Portable restitution of federated source outcomes and attributed facts."""

from importlib.metadata import version

from .coverage import project_coverage
from .documents import project_tier, warning_count
from .report import render_json
from .schema import VERSIONED_SCHEMAS, validator


def source_report(source, *, engineering=True):
    config = source.config
    row = {
        "key": source.key, "outcome": source.outcome, "reason": source.reason,
        "namespaces": sorted(config.source["namespaces"]) if config else None,
        "effective_policies": config.settings if config else None,
        "waivers": config.waivers if config else None,
    }
    if engineering:
        row.update(
            commit=source.commit,
            branch=source.branch,
            revision_state=("unavailable" if source.commit is None else
                            "branch" if source.branch is not None else "detached"),
            workspace=source.workspace, workspace_reason=source.workspace_reason,
            artifacts=source.artifact_count if source.outcome == "complete" else None,
            observed_artifacts=source.artifact_count if source.records else None,
            policy_results=source.policy_results,
            waiver_usage=list(source.waiver_usage) if source.waiver_usage is not None else None,
        )
    return row


def observed_edges(graph):
    if graph is None:
        return None
    entries = {entry["record"]["id"]: entry for entry in graph["artifacts"]}
    return [
        {"artifact": ref["source"], "source": entries[ref["source"]]["location"]["source"],
         "relationship": entries[ref["source"]]["record"]["relationships"][ref["edge_index"]],
         "target_source": entries[target]["location"]["source"]}
        for target, refs in graph["incoming"].items() for ref in refs
    ]


def reports(command, snapshot, diagnostics, recovery, selected=(), *, shown=None):
    federation = snapshot.federation
    common = federation.common
    engineering = command == "validate"
    version_key = "report_version" if engineering else "policies_version"
    code = 2 if recovery or snapshot.operational else int(snapshot.errors > 0)
    detected = len(snapshot.diagnostics) + int(recovery)
    payload = {
        version_key: ("0.4" if snapshot.documents is None else "0.8" if project_tier(snapshot.documents)
                      else "0.6") if engineering else "0.3",
        "tool_version": version("reqspindle"),
        "status": ("success", "invalid", "failure")[code], "context": common.context,
        "project": common.document["project"], "selection": sorted(set(selected)),
        "sources": [source_report(source, engineering=engineering)
                    for key, source in federation.sources.items() if engineering or not selected or key in selected],
        "diagnostics": diagnostics if shown is None else shown,
        "diagnostics_complete": detected == len(diagnostics),
        "diagnostic_counts": {"detected": detected, "exported": len(diagnostics),
                              "omitted": detected - len(diagnostics)},
    }
    if engineering:
        available = all(source.policy_results is not None for source in federation.sources.values())
        compliance = "not_evaluated"
        if available:
            warnings = snapshot.warnings - warning_count(snapshot.diagnostics)
            if snapshot.errors or warnings or snapshot.infos:
                compliance = "non_compliant"
            elif snapshot.waived:
                compliance = "compliant_with_waivers"
            else:
                compliance = "compliant"
        payload.update(
            collection_complete=federation.complete,
            integrity=snapshot.integrity, evaluation_complete=available,
            policy_compliance=compliance,
            graph_availability=("authoritative" if snapshot.graph is not None else
                                "observed" if federation.observed_graph is not None else "unavailable"),
            graph=snapshot.graph,
            observed_edges=observed_edges(federation.observed_graph) if snapshot.graph is None else None,
            edge_states=federation.edge_states,
            dependencies=[{"source": a, "target": b} for a, b in federation.dependencies],
            coverage=project_coverage(snapshot.coverage) if snapshot.coverage is not None else None,
            summary={"files": snapshot.files, "artifacts": snapshot.artifacts, "errors": snapshot.errors + int(recovery),
                     "warnings": snapshot.warnings, "infos": snapshot.infos, "waived": snapshot.waived},
        )
    return code, payload


def encode(report):
    if "context" in report:
        key = ("report", report["report_version"]) if "report_version" in report else ("policies", "0.3")
        validator(VERSIONED_SCHEMAS[key]).validate(report)
    elif report.get("report_version") in ("0.5", "0.7"):
        validator(VERSIONED_SCHEMAS["report", report["report_version"]]).validate(report)
    elif report.get("rules_version") == "0.3":
        validator(VERSIONED_SCHEMAS["rules", "0.3"]).validate(report)
    return render_json(report)


def render_text(report):
    lines = [f'{report["project"]} [{report["context"]}] | {report["status"]}']
    if "collection_complete" in report:
        complete = "complete" if report["collection_complete"] else "incomplete"
        lines.append(f'Collection {complete}. Integrity {report["integrity"]}. '
                     f'Graph {report["graph_availability"]}. Policy {report["policy_compliance"]}.')
    for source in report["sources"]:
        reason = source["reason"]
        suffix = f" ({reason})" if reason else ""
        provenance = f', workspace {source["workspace"]}' if "workspace" in source else ""
        lines.append(f'{source["key"]}: {source["outcome"]}{suffix}{provenance}')
    for item in report["diagnostics"]:
        place = item["location"] or {}
        where = "/".join(place[key] for key in ("source", "path") if place.get(key))
        lines.append(f'{where or "project"} | {item["severity"]} {item["code"]}: {item["message"]}')
    omitted = report["diagnostic_counts"]["omitted"]
    if omitted:
        lines.append(f"{omitted} diagnostics omitted.")
    return ("\n".join(lines) + "\n").encode("utf-8")
