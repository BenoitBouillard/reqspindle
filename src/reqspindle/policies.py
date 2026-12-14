"""Evaluate policy candidates and exact waivers against a valid graph."""

from .configuration import identity_key
from .rules import HYGIENE, OBSOLETE_REFERENCE, POLICIES, TEST_COVERAGE


def result(rule):
    return {"rule": rule.code, "unit": rule.unit,
            "summary": dict.fromkeys(("passed", "violated", "waived", "not_applicable", "disabled"), 0),
            "violations_by_severity": dict.fromkeys(("error", "warning", "info"), 0)}


def record_outcome(run, row, outcome, severity=None, entry=None, identity=None, *,
                   source_status=None, declaration_location=None, **details):
    row["summary"][outcome] += 1
    if outcome == "violated":
        row["violations_by_severity"][severity] += 1
    if outcome in ("violated", "waived"):
        emission = len(run.diagnostics)
        run.add(row["rule"], entry["location"] if entry else declaration_location, identity["artifact"],
                severity=severity, identity=identity, outcome=outcome, **details)
        if run.capture_portal:
            run.diagnostic_contexts[emission] = source_status
            if outcome == "waived":
                run.matched_waivers.add(identity_key(identity))


class PolicyGraph:
    def __init__(self, graph):
        self.incoming = graph["incoming"]
        self.entries = {entry["record"]["id"]: entry for entry in graph["artifacts"]}
        self.records = {key: entry["record"] for key, entry in self.entries.items()}
        self.active_types = {record["type"] for record in self.records.values()
                             if record["status"] != "obsolete"}
        self.by_owner = {}
        for key, entry in self.entries.items():
            owner = entry["location"]["source"]
            self.by_owner.setdefault(owner, {})[key] = entry["record"]


def evaluate_policies(graph, run, coverage, *, configuration=None, owner=None,
                      external=None, usage=None):
    indexed = graph if isinstance(graph, PolicyGraph) else PolicyGraph(graph)
    entries, records = indexed.entries, indexed.records
    candidates = records if owner is None else indexed.by_owner.get(owner, {})
    open_scope = external is not None
    external = external or {}
    configuration = configuration or run.configuration
    settings = {row["rule"]: {item["status"]: item for item in row["settings"]}
                for row in configuration.settings}
    waivers = {identity_key(decl): decl for decl in configuration.waivers}
    rules = {rule.code: rule for rule in POLICIES}
    rows = {code: result(rule) for code, rule in rules.items()}
    if open_scope:
        for row in rows.values():
            row["unevaluated"] = dict.fromkeys(("intrinsic", "context", "condition"), 0)
    matched = set()
    unmatched = {}
    coverage_ledger = []
    coverage_usage = []

    def adjudicate(rule, source, applicable, condition, edge=None):
        code = rule.code
        severity = origin = policy_reason = None
        source_status = records[source]["status"]
        if applicable is None:
            outcome, reason = "unevaluated", None
            policy_reason = "intrinsic"
        elif not applicable:
            outcome, reason = "not_applicable", "rule_not_applicable"
            policy_reason = "intrinsic"
        else:
            setting = settings[code][source_status]
            severity, origin = setting["severity"], setting["origin"]
            if severity == "off":
                outcome, reason = "disabled", "rule_disabled"
            elif rule.context and not setting["bypass_context"] and indexed.active_types.isdisjoint(rule.context):
                outcome, reason = (("unevaluated", None) if open_scope
                                   else ("not_applicable", "rule_not_applicable"))
                policy_reason = "context"
            else:
                condition_met = condition()
                if condition_met is None:
                    outcome, reason = "unevaluated", None
                    policy_reason = "condition"
                elif condition_met:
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
        if outcome == "unevaluated":
            rows[code]["unevaluated"][policy_reason] += 1
        else:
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
            for ref in indexed.incoming[identity]:
                source = records[ref["source"]]
                if (source["status"] != "obsolete"
                        and source["relationships"][ref["edge_index"]]["type"] in rule.kinds):
                    return True
            return None if open_scope else False
        if any(edge["type"] in rule.kinds and records[edge["target"]]["status"] != "obsolete"
               for edge in records[identity].get("relationships", ())):
            return True
        if any(edge["type"] in rule.kinds for edge in external.get(identity, ())):
            return None
        return False

    completeness = {}
    lifecycle = {}
    for rule in POLICIES:
        if rule.category == "completeness" and rule.code != TEST_COVERAGE:
            completeness.setdefault(rule.candidate_type, []).append(rule)
        elif rule.category == "lifecycle" and rule.kinds:
            lifecycle[rule.kinds[0]] = rule

    for source in candidates:
        fact = coverage.get(source)
        if fact is not None:
            adjudicate(rules[TEST_COVERAGE], source, fact.assessed,
                       lambda: True if fact.mask else None if open_scope else False)

    for source, record in candidates.items():
        for rule in completeness.get(record["type"], ()):
            adjudicate(rule, source, True, lambda: has_link(rule, source))
        for edge in (*record.get("relationships", ()), *external.get(source, ())):
            target = records.get(edge["target"])
            target_status = target["status"] if target else None
            adjudicate(rules[OBSOLETE_REFERENCE], source, record["status"] != "obsolete",
                       lambda: None if target_status is None else target_status != "obsolete", edge)
            rule = lifecycle.get(edge["type"])
            if rule:
                applicable = record["status"] == "approved" and (
                    None if target_status is None else target_status != "obsolete"
                )
                adjudicate(rule, source, applicable,
                           lambda: None if target_status is None else target_status == "approved", edge)

    severity = settings[HYGIENE][None]["severity"]
    for key, decl in waivers.items():
        source = entries.get(decl["artifact"])
        used = key in matched
        reason = None
        if not used:
            reason = "artifact_missing" if source is None else unmatched.get(key, "relationship_missing")
        status = "used" if used else "unknown" if reason is None else "unused"
        if usage is not None:
            usage.append({
                "key": {k: decl[k] for k in ("rule", "artifact", "relationship") if k in decl},
                "usage": status, "unused_reason": reason,
            })
        if decl["rule"] == TEST_COVERAGE:
            coverage_usage.append({
                "key": {"rule": TEST_COVERAGE, "artifact": decl["artifact"]},
                "usage": status, "unused_reason": reason,
            })
        if severity == "off":
            record_outcome(run, rows[HYGIENE], "disabled")
        elif used:
            record_outcome(run, rows[HYGIENE], "passed")
        elif reason is None:
            rows[HYGIENE]["unevaluated"]["condition"] += 1
        else:
            identity = {"rule": HYGIENE, "artifact": decl["artifact"], "waiver_rule": decl["rule"]}
            if "relationship" in decl:
                identity["relationship"] = decl["relationship"]
            declaration_location = {"source": owner, "path": "reqspindle.yaml"} if owner else None
            record_outcome(run, rows[HYGIENE], "violated", severity, source, identity,
                           declaration_location=declaration_location, reason=reason)
    return list(rows.values()), tuple(coverage_ledger), tuple(coverage_usage)
