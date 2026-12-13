"""Evaluate policy candidates and exact waivers against a valid graph."""

from .configuration import identity_key
from .rules import HYGIENE, OBSOLETE_REFERENCE, POLICIES, TEST_COVERAGE


def result(rule):
    return {"rule": rule.code, "unit": rule.unit,
            "summary": dict.fromkeys(("passed", "violated", "waived", "not_applicable", "disabled"), 0),
            "violations_by_severity": dict.fromkeys(("error", "warning", "info"), 0)}


def record_outcome(run, row, outcome, severity=None, entry=None, identity=None, *,
                   source_status=None, **details):
    row["summary"][outcome] += 1
    if outcome == "violated":
        row["violations_by_severity"][severity] += 1
    if outcome in ("violated", "waived"):
        emission = len(run.diagnostics)
        run.add(row["rule"], entry["location"] if entry else None, identity["artifact"],
                severity=severity, identity=identity, outcome=outcome, **details)
        if run.capture_portal:
            run.diagnostic_contexts[emission] = source_status
            if outcome == "waived":
                run.matched_waivers.add(identity_key(identity))


def evaluate_policies(graph, run, coverage):
    entries = {entry["record"]["id"]: entry for entry in graph["artifacts"]}
    records = {key: entry["record"] for key, entry in entries.items()}
    active_types = {record["type"] for record in records.values() if record["status"] != "obsolete"}
    settings = {row["rule"]: {item["status"]: item for item in row["settings"]}
                for row in run.configuration.settings}
    waivers = {identity_key(decl): decl for decl in run.configuration.waivers}
    rules = {rule.code: rule for rule in POLICIES}
    rows = {code: result(rule) for code, rule in rules.items()}
    matched = set()
    unmatched = {}
    coverage_ledger = []
    coverage_usage = []

    def adjudicate(rule, source, applicable, condition, edge=None):
        code = rule.code
        severity = origin = policy_reason = None
        source_status = records[source]["status"]
        if not applicable:
            outcome, reason = "not_applicable", "rule_not_applicable"
            policy_reason = "intrinsic"
        else:
            setting = settings[code][source_status]
            severity, origin = setting["severity"], setting["origin"]
            if severity == "off":
                outcome, reason = "disabled", "rule_disabled"
            elif rule.context and not setting["bypass_context"] and active_types.isdisjoint(rule.context):
                outcome, reason = "not_applicable", "rule_not_applicable"
                policy_reason = "context"
            elif condition():
                outcome, reason = "passed", "violation_absent"
            else:
                outcome, reason = "violated", None
        key = (code, source, edge["type"] if edge else None, edge["target"] if edge else None)
        decl = waivers.get(key)
        details = {}
        if decl:
            if outcome == "violated":
                matched.add(key)
                outcome = "waived"
                details["rationale"] = decl["rationale"]
            else:
                unmatched[key] = reason
        identity = None
        if outcome in ("violated", "waived"):
            identity = {"rule": code, "artifact": source}
            if edge:
                identity["relationship"] = edge
        record_outcome(run, rows[code], outcome, severity, entries[source], identity,
                       source_status=source_status, **details)
        if code == TEST_COVERAGE:
            coverage_ledger.append({
                "requirement_id": source, "outcome": outcome, "reason": policy_reason,
                "severity": severity, "origin": origin,
                "waiver_identity": identity if outcome == "waived" else None,
            })
            if outcome == "waived":
                run.matched_waivers.add(key)

    def has_link(rule, identity):
        if rule.direction == "incoming":
            for ref in graph["incoming"][identity]:
                source = records[ref["source"]]
                if (source["status"] != "obsolete"
                        and source["relationships"][ref["edge_index"]]["type"] in rule.kinds):
                    return True
            return False
        return any(edge["type"] in rule.kinds and records[edge["target"]]["status"] != "obsolete"
                   for edge in records[identity].get("relationships", ()))

    completeness = {}
    lifecycle = {}
    for rule in POLICIES:
        if rule.category == "completeness" and rule.code != TEST_COVERAGE:
            completeness.setdefault(rule.candidate_type, []).append(rule)
        elif rule.category == "lifecycle" and rule.kinds:
            lifecycle[rule.kinds[0]] = rule

    for source, fact in coverage.items():
        adjudicate(rules[TEST_COVERAGE], source, fact.assessed, lambda: bool(fact.mask))

    for source, record in records.items():
        for rule in completeness.get(record["type"], ()):
            adjudicate(rule, source, True, lambda: has_link(rule, source))
        for edge in record.get("relationships", ()):
            target_status = records[edge["target"]]["status"]
            adjudicate(rules[OBSOLETE_REFERENCE], source, record["status"] != "obsolete",
                       lambda: target_status != "obsolete", edge)
            rule = lifecycle.get(edge["type"])
            if rule:
                adjudicate(rule, source, record["status"] == "approved" and target_status != "obsolete",
                           lambda: target_status == "approved", edge)

    severity = settings[HYGIENE][None]["severity"]
    for key, decl in waivers.items():
        source = entries.get(decl["artifact"])
        used = key in matched
        reason = None
        if not used:
            reason = "artifact_missing" if source is None else unmatched.get(key, "relationship_missing")
        if decl["rule"] == TEST_COVERAGE:
            coverage_usage.append({
                "key": {"rule": TEST_COVERAGE, "artifact": decl["artifact"]},
                "usage": "used" if used else "unused", "unused_reason": reason,
            })
        if severity == "off":
            record_outcome(run, rows[HYGIENE], "disabled")
        elif used:
            record_outcome(run, rows[HYGIENE], "passed")
        else:
            identity = {"rule": HYGIENE, "artifact": decl["artifact"], "waiver_rule": decl["rule"]}
            if "relationship" in decl:
                identity["relationship"] = decl["relationship"]
            record_outcome(run, rows[HYGIENE], "violated", severity, source, identity, reason=reason)
    return list(rows.values()), tuple(coverage_ledger), tuple(coverage_usage)
