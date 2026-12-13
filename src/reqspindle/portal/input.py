"""Check and freeze the evaluator-owned handoff to the portal generator."""

from collections import Counter
from hashlib import sha256

from ..configuration import identity_key
from ..coverage import METHOD_MASK, RequirementCoverage, project_coverage, ratio
from ..graph import ENDPOINTS
from ..report import render_json
from ..rules import HYGIENE, POLICIES, TEST_COVERAGE, catalogue
from ..schema import portal_schema, validator
from .canonical import freeze

SCHEMA = validator(portal_schema("normalized-input-2"))


def validate_graph(graph):
    records = {entry["record"]["id"]: entry["record"] for entry in graph["artifacts"]}
    if list(records) != sorted(records) or len(records) != len(graph["artifacts"]):
        raise ValueError("Inconsistent normalized artifact population")
    incoming = {key: [] for key in records}
    for key, record in records.items():
        edges = record.get("relationships", ())
        tuples = [(edge["type"], edge["target"]) for edge in edges]
        if tuples != sorted(set(tuples)):
            raise ValueError("Inconsistent normalized outgoing relationships")
        for index, (relation, target) in enumerate(tuples):
            endpoint = ENDPOINTS.get(relation)
            if (endpoint is None or target == key or target not in incoming
                    or record["type"] != endpoint[0] or records[target]["type"] not in endpoint[1]):
                raise ValueError("Missing normalized relationship endpoint")
            incoming[target].append({"source": key, "edge_index": index})
    if incoming != graph["incoming"]:
        raise ValueError("Inconsistent normalized incoming relationships")
    return records


def validate_scope(diagnostics, scope, records, usage, ledger):
    for ordinal, (record, entry) in enumerate(zip(diagnostics, scope, strict=True)):
        digest = sha256(render_json(record)).hexdigest()
        if entry["ordinal"] != ordinal or entry["record_sha256"] != digest:
            raise ValueError("Diagnostic scope does not bind to selected record")
        fact = entry["fact"]
        if fact["availability"] != "established":
            continue
        if fact["candidate"] != record.get("identity") or record.get("outcome") not in (
            "waived", "violated",
        ):
            raise ValueError("Diagnostic scope does not bind to candidate")
        candidate = fact["candidate"]
        if fact["kind"] == "waiver_hygiene":
            if candidate["rule"] != HYGIENE or record["code"] != HYGIENE:
                raise ValueError("Invalid hygiene scope")
            declaration = {**candidate, "rule": candidate["waiver_rule"]}
            matched = usage.get(identity_key(declaration))
            if matched is None:
                raise ValueError("Unknown hygiene declaration")
            if records and (matched["usage"] != "unused" or (
                    declaration["rule"] == TEST_COVERAGE and matched["unused_reason"] != record["reason"])):
                raise ValueError("Hygiene scope differs from waiver usage")
        else:
            status = fact["original_lifecycle"]
            artifact = records.get(candidate["artifact"])
            edge = candidate.get("relationship")
            if (candidate["rule"] != record["code"] or status != fact["context_key"]
                    or (records and artifact is None)
                    or (artifact is not None and (status != artifact["status"]
                        or (edge is not None and edge not in artifact.get("relationships", ()))))):
                raise ValueError("Inconsistent adjudicated lifecycle")

            if candidate["rule"] == TEST_COVERAGE and records:
                row = ledger[candidate["artifact"]]
                if (row["outcome"] != record["outcome"] or row["severity"] != record["severity"]
                        or (row["outcome"] == "waived" and row["waiver_identity"] != candidate)):
                    raise ValueError("Coverage diagnostic differs from ledger")


def validate_coverage(data, records, usage):
    required_ids = [identity for identity, record in records.items()
                    if record["type"] == "requirement"]
    coverage = data["coverage"]
    rows = (coverage["requirements"], data["coverage_policy"], data["traceability_facts"])
    if any([row["requirement_id"] for row in population] != required_ids for population in rows):
        raise ValueError("Inconsistent coverage identities")
    settings = next(row["settings"][0] for row in data["settings"]
                    if row["rule"] == TEST_COVERAGE)
    context = any(r["type"] == "test_case" and r["status"] != "obsolete" for r in records.values())
    ledger = {}
    reconstructed = {}
    for identity, fact, policy, authority in zip(required_ids, *rows, strict=True):
        record = records[identity]
        status = record["status"]
        mask = 0
        links = []
        for ref in data["graph"]["incoming"][identity]:
            source = records[ref["source"]]
            if source["relationships"][ref["edge_index"]]["type"] == "verifies":
                eligible = source["status"] == "approved"
                links.append((source["id"], eligible))
                if eligible:
                    mask |= METHOD_MASK[source["method"]]
        links = tuple(sorted(links))
        expected_flags = [{"test_id": test, "eligible": eligible} for test, eligible in links]
        if authority["verifies"] != expected_flags or authority["method_mask"] != mask:
            raise ValueError("Inconsistent direct test eligibility")

        descendants = fact["descendant_coverage"]
        assessed, covered = descendants["assessed"], descendants["covered"]
        if covered > assessed or assessed >= len(required_ids) or descendants != ratio(assessed, covered):
            raise ValueError("Inconsistent descendant indicator")
        reconstructed[identity] = RequirementCoverage(status, links, mask, (assessed, covered))

        key = TEST_COVERAGE, identity, None, None
        waived = None
        reason = None
        severity, origin = settings["severity"], settings["origin"]
        if status != "approved":
            outcome, reason, severity, origin = "not_applicable", "intrinsic", None, None
        elif severity == "off":
            outcome = "disabled"
        elif not (context or settings["bypass_context"]):
            outcome, reason = "not_applicable", "context"
        elif mask:
            outcome = "passed"
        elif key in usage:
            outcome, waived = "waived", usage[key]["key"]
        else:
            outcome = "violated"
        if policy != {"requirement_id": identity, "outcome": outcome, "reason": reason,
                      "severity": severity, "origin": origin, "waiver_identity": waived}:
            raise ValueError("Coverage ledger differs from established inputs")
        ledger[identity] = policy

    if coverage != project_coverage(reconstructed):
        raise ValueError("Coverage aggregate or requirement facts differ from direct eligibility")
    for key, row in usage.items():
        if key[0] != TEST_COVERAGE:
            continue
        identity = key[1]
        outcome = ledger.get(identity, {}).get("outcome")
        reasons = {None: "artifact_missing", "not_applicable": "rule_not_applicable",
                   "disabled": "rule_disabled", "passed": "violation_absent", "waived": None}
        if outcome not in reasons or row["unused_reason"] != reasons[outcome] or row["usage"] != (
            "used" if outcome == "waived" else "unused"
        ):
            raise ValueError("Coverage waiver differs from ledger")
    result = next(row for row in data["results"] if row["rule"] == TEST_COVERAGE)
    outcomes = Counter(row["outcome"] for row in ledger.values())
    severities = Counter(row["severity"] for row in ledger.values() if row["outcome"] == "violated")
    if result["summary"] != dict.fromkeys(result["summary"], 0) | outcomes or (
        result["violations_by_severity"] != dict.fromkeys(result["violations_by_severity"], 0) | severities
    ):
        raise ValueError("Coverage result totals differ from ledger")
    return ledger


def freeze_input(data):
    """Admit justified data without consulting sources or reevaluating rules."""
    SCHEMA.validate(data)
    evaluation = data["evaluation"]
    graph = data["graph"]
    engineering = data["mode"] == "engineering"
    if (evaluation["status"], evaluation["exit_code"]) not in {("success", 0), ("invalid", 1)}:
        raise ValueError("Portal input requires known normal validation")
    if (engineering != (graph is not None) or engineering != evaluation["graph_available"]
            or engineering != evaluation["evaluation_complete"]
            or engineering != (evaluation["integrity"] == "valid")
            or (not engineering and evaluation["exit_code"] != 1)):
        raise ValueError("Inconsistent portal graph availability")
    if evaluation["summary"] is None or evaluation["restitution"] is None:
        raise ValueError("Portal input requires complete restitution facts")
    if data["catalogue"] != catalogue():
        raise ValueError("Portal input does not match the installed rule catalogue")
    provenance = data["provenance"]
    sources = provenance["sources"]
    config_available = provenance["project"] is not None
    if (config_available != (data["settings"] is not None)
            or config_available != (data["waivers"] is not None)
            or config_available != (data["waiver_usage"] is not None)
            or provenance["project_id"] != data["portal_options"]["project_id"]["value"]
            or sources is None or (not config_available and sources)
            or provenance["cleanliness"] != (sources[0]["workspace"] if sources else "unknown")
            or (engineering and (not sources or not config_available))):
        raise ValueError("Inconsistent project provenance")
    if engineering:
        if data["results"] is None or [row["rule"] for row in data["results"]] != [
            rule.code for rule in POLICIES
        ]:
            raise ValueError("Portal input lacks complete policy results")
        records = validate_graph(graph)
        if evaluation["summary"]["artifacts"] != len(records):
            raise ValueError("Portal graph and summary counts disagree")
    else:
        records = {}
        if data["results"] is not None or data["resources"]:
            raise ValueError("Unavailable policy results or media cannot be supplied")

    diagnostics = data["diagnostics"]
    restitution = evaluation["restitution"]
    counts = restitution["diagnostic_counts"]
    test_total = sum(evaluation["summary"][key] for key in ("errors", "warnings", "infos", "waived"))
    if (counts["detected"] != test_total or counts["exported"] != len(diagnostics)
            or counts["detected"] != counts["exported"] + counts["omitted"]
            or restitution["diagnostics_complete"] != (counts["omitted"] == 0)):
        raise ValueError("Inconsistent selected diagnostic counts")

    waivers = [identity_key(row) for row in data["waivers"] or ()]
    usage = data["waiver_usage"] or ()
    usage_keys = [identity_key(row["key"]) for row in usage]
    if (len(waivers) != len(set(waivers)) or waivers != usage_keys
            or (engineering and any(row["usage"] == "unknown" for row in usage))):
        raise ValueError("Inconsistent exact waiver usage")
    usage_by_key = dict(zip(usage_keys, usage, strict=True))
    ledger = validate_coverage(data, records, usage_by_key) if engineering else {}
    if engineering:
        for severity, bucket in (("error", "errors"), ("warning", "warnings"), ("info", "infos")):
            if sum(row["violations_by_severity"][severity] for row in data["results"]) != evaluation["summary"][bucket]:
                raise ValueError("Complete severity totals differ from authoritative policy results")
        if sum(row["summary"]["waived"] for row in data["results"]) != evaluation["summary"]["waived"]:
            raise ValueError("Complete waiver total differs from authoritative policy results")
    validate_scope(diagnostics, data["diagnostic_scope"], records, usage_by_key, ledger)
    return freeze(data)
