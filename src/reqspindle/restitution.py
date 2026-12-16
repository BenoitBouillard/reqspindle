"""Canonical diagnostic selection and report assembly."""

from hashlib import sha256
from importlib.metadata import version
from itertools import groupby

from .configuration import identity_key
from .coverage import project_coverage
from .documents import project_tier, warning_count
from .rules import TEST_COVERAGE
from .report import OPERATIONAL, diagnostic_key, render_json

ITEM_LIMIT = 65_536
ARRAY_LIMIT = 16_777_216
COUNT_LIMIT = 1000
STATUS = ("success", "invalid", "failure")
RECOVERY = {
    "code": "INTERNAL_FAILURE", "severity": "error", "message": "Report restitution failed.",
    "artifact_id": None, "location": None, "related_locations": [],
    "related_location_count": 0, "details_complete": True,
}


def byte_size(value):
    return len(render_json(value)) - 1


def ordering(item):
    identity = item.get("identity", {})
    edge = identity.get("relationship", {})
    if item["code"] in OPERATIONAL:
        priority = 0
    elif item.get("outcome") == "waived":
        priority = 5
    elif item["severity"] == "error":
        priority = 2 if identity else 1
    else:
        priority = 3 if item["severity"] == "warning" else 4
    stable = (identity.get("rule"), identity.get("artifact"), identity.get("waiver_rule"),
              edge.get("type"), edge.get("target"))
    return priority, diagnostic_key(item), tuple(value or "" for value in stable)


def full_order(diagnostics):
    def key(emission):
        return ordering(emission[1])

    # The emission index keeps the original stable ordering for identical rows.
    for _, group in groupby(sorted(enumerate(diagnostics), key=key), key=key):
        tied = list(group)
        if len(tied) > 1:
            tied.sort(key=lambda emission: render_json(emission[1]))
        yield from tied


def best_prefix(item, owner, name, dependent=None):
    original = owner[name]
    extra = owner[dependent] if dependent else ()
    owner[name] = []
    if dependent:
        owner[dependent] = []
    size = byte_size(item)
    if size > ITEM_LIMIT:
        return None
    length = 0
    for index, value in enumerate(original):
        increase = byte_size(value) + bool(index)
        if index < len(extra):
            increase += byte_size(extra[index]) + bool(index)
        if size + increase > ITEM_LIMIT:
            break
        size += increase
        length += 1
    owner[name] = original[:length]
    if dependent:
        owner[dependent] = extra[:length]
    return size


def reduce_item(item):
    size = byte_size(item)
    if size <= ITEM_LIMIT:
        return item, size
    reduced = {**item, "details_complete": False}
    if "rationale" in reduced:
        del reduced["rationale"]
        size = byte_size(reduced)
        if size <= ITEM_LIMIT:
            return reduced, size

    cycle = reduced.get("details")
    if cycle is not None:
        cycle = reduced["details"] = cycle.copy()
        if cycle["cycle_example"] is not None:
            cycle["cycle_example"] = None
            size = byte_size(reduced)
            if size <= ITEM_LIMIT:
                return reduced, size
    lists = [(reduced, "related_locations", None)]
    if cycle is not None:
        lists += [(cycle, "member_locations", None), (cycle, "relationships", None),
                  (cycle, "members", "member_locations")]
    for owner, name, dependent in lists:
        size = best_prefix(reduced, owner, name, dependent)
        if size is not None:
            return reduced, size
    return None


def _selected_emissions(diagnostics):
    selected, size = [], 2
    for emission, item in full_order(diagnostics):
        choice = reduce_item(item)
        if choice is None:
            continue
        reduced, length = choice
        next_size = size + length + bool(selected)
        if len(selected) == COUNT_LIMIT or next_size > ARRAY_LIMIT:
            break
        selected.append((emission, reduced))
        size = next_size
    return selected


def select_diagnostics(diagnostics):
    return [record for _, record in _selected_emissions(diagnostics)]


def qualify_portal(snapshot):
    """Restitute once and bind authoritative scope to exact selected rows."""
    selection = _selected_emissions(snapshot.diagnostics)
    diagnostics = [record for _, record in selection]
    code, report = _validation_report(snapshot, diagnostics, recovery=False)
    contexts = dict(snapshot.diagnostic_contexts)
    scope = []
    for ordinal, (emission, record) in enumerate(selection):
        fact = {"availability": "unavailable"}
        if emission in contexts:
            status = contexts[emission]
            fact = {
                "availability": "established",
                "origin": "same_run_policy_adjudicator",
                "kind": "lifecycle_policy" if status is not None else "waiver_hygiene",
                "candidate": record["identity"],
                "context_key": status,
                "original_lifecycle": status,
            }
        scope.append({"ordinal": ordinal, "record_sha256": sha256(render_json(record)).hexdigest(),
                      "fact": fact})
    usage = None
    if snapshot.configuration is not None:
        usage = []
        coverage_usage = {identity_key(row["key"]): row for row in snapshot.coverage_waiver_usage or ()}
        for declaration in snapshot.configuration.waivers:
            key = {name: declaration[name] for name in ("rule", "artifact", "relationship")
                   if name in declaration}
            if identity_key(declaration) in snapshot.matched_waivers:
                state = "used"
            else:
                state = "unused" if report["evaluation_complete"] else "unknown"
            row = {"key": key, "usage": state}
            if key["rule"] == TEST_COVERAGE:
                row = (coverage_usage[identity_key(declaration)] if report["graph"] is not None
                       else {**row, "unused_reason": None})
            usage.append(row)
    return code, report, scope, usage


def configuration_fields(config):
    return {
        "project": config.project if config else None,
        "effective_policies": config.settings if config else None,
        "waivers": config.waivers if config else None,
    }


def validation_report(snapshot, recovery=False, selected=()):
    if snapshot.federation is not None:
        from .federated_report import reports

        selection = [(None, RECOVERY)] if recovery else _selected_emissions(snapshot.diagnostics)
        diagnostics = [row for _, row in selection]
        if selected and not recovery:
            wanted = set(selected)
            shown = [
                row for emission, row in selection
                if matches_sources(snapshot.diagnostics[emission], wanted)
            ]
        else:
            shown = diagnostics
        return reports("validate", snapshot, diagnostics, recovery, selected, shown=shown)
    diagnostics = [RECOVERY] if recovery else select_diagnostics(snapshot.diagnostics)
    return _validation_report(snapshot, diagnostics, recovery)


def matches_sources(diagnostic, wanted):
    primary = (diagnostic["location"] or {}).get("source")
    return primary is None or primary in wanted or any(
        place["source"] in wanted for place in diagnostic["related_locations"]
    )


def _validation_report(snapshot, diagnostics, recovery):
    errors = snapshot.errors + int(recovery)
    detected = len(snapshot.diagnostics) + int(recovery)
    omitted = detected - len(diagnostics)
    complete = snapshot.policy_results is not None
    compliance = "not_evaluated"
    if complete:
        warnings = snapshot.warnings - warning_count(snapshot.diagnostics)
        if errors - int(recovery) or warnings or snapshot.infos:
            compliance = "non_compliant"
        else:
            compliance = "compliant_with_waivers" if snapshot.waived else "compliant"
    code = 2 if recovery or snapshot.operational else int(bool(errors))
    return code, {
        "report_version": "0.3" if snapshot.documents is None else "0.7" if project_tier(snapshot.documents) else "0.5", "tool_version": version("reqspindle"), "status": STATUS[code],
        **configuration_fields(snapshot.configuration),
        "sources": [snapshot.provenance] if snapshot.provenance is not None else [],
        "integrity": snapshot.integrity, "evaluation_complete": complete,
        "policy_compliance": compliance, "policy_results": snapshot.policy_results,
        "graph": snapshot.graph if code != 2 and complete else None,
        "coverage": project_coverage(snapshot.coverage) if code != 2 and complete else None,
        "coverage_policy": list(snapshot.coverage_policy) if code != 2 and complete else None,
        "summary": {
            "files": snapshot.files, "artifacts": snapshot.artifacts, "errors": errors,
            "warnings": snapshot.warnings, "infos": snapshot.infos, "waived": snapshot.waived,
        },
        "diagnostics_complete": omitted == 0,
        "diagnostic_counts": {"detected": detected, "exported": len(diagnostics), "omitted": omitted},
        "diagnostics": diagnostics,
    }


def discovery_report(command, snapshot, catalogue=None, recovery=False, selected=(), installed=False):
    diagnostics = [RECOVERY] if recovery else select_diagnostics(snapshot.diagnostics)
    if snapshot.federation is not None:
        from .federated_report import reports

        return reports(command, snapshot, diagnostics, recovery, selected)
    code = 2 if recovery or snapshot.operational else int(bool(snapshot.errors))
    fields = configuration_fields(snapshot.configuration if not code else None)
    if command == "rules":
        fields = {"rules": catalogue if not code else None}
    return code, {
        f"{command}_version": "0.3" if installed else "0.2", "tool_version": version("reqspindle"),
        "status": STATUS[code], "diagnostics": diagnostics, **fields,
    }


def render_m2_text(payload, *, verbose=False):
    if "context" in payload:
        from .federated_report import render_text

        return render_text(payload)
    lines = [payload["status"].capitalize()]
    if "project" in payload and payload["project"] is not None:
        lines.append(payload["project"])
    validation = "report_version" in payload
    if validation:
        summary = payload["summary"]
        lines.append(", ".join(f"{value} {name}" for name, value in summary.items()))
        lines.append(f'Integrity {payload["integrity"]}, compliance {payload["policy_compliance"]}.')
        evaluation = "complete" if payload["evaluation_complete"] else "incomplete"
        diagnostics = "complete" if payload["diagnostics_complete"] else "incomplete"
        counts = payload["diagnostic_counts"]
        lines.append(f"Evaluation {evaluation}. Diagnostics {diagnostics}: "
                     f'{counts["detected"]} detected, {counts["exported"]} exported, '
                     f'{counts["omitted"]} omitted.')
        if counts["omitted"]:
            lines.append(f'{payload["diagnostic_counts"]["omitted"]} diagnostics omitted.')
    for entry in payload.get("rules") or []:
        lines.append(f'{entry["code"]}: {entry["description"]}')
    if verbose or not validation:
        for entry in payload.get("effective_policies") or []:
            settings = ", ".join(
                f'{item["status"] or "all"}={item["severity"]} ({item["origin"]}'
                f'{", bypass context" if verbose and item["bypass_context"] else ""})'
                for item in entry["settings"]
            )
            lines.append(f'{entry["rule"]}: {settings}')
    if verbose and payload.get("policy_results") is not None:
        for row in payload["policy_results"]:
            counts = ", ".join(f"{count} {outcome}" for outcome, count in row["summary"].items())
            violations = ", ".join(f"{count} {severity}"
                                   for severity, count in row["violations_by_severity"].items())
            lines.append(f'{row["rule"]} ({row["unit"]}): {counts}; violations {violations}.')
    for item in payload["diagnostics"]:
        loc = item["location"] or {}
        if validation:
            place = "/".join(loc[field] for field in ("source", "path") if loc.get(field))
            label = item["severity"]
            if item.get("outcome") == "waived":
                label += ", waived"
        else:
            place = loc.get("path") or loc.get("source")
            label = item.get("outcome", item["severity"])
        prefix = f"{place}: " if place else ""
        lines.append(f'{prefix}{item["code"]} ({label}): {item["message"]}')
    return ("\n".join(lines) + "\n").encode("utf-8")
