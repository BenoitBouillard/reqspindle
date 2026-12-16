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
DOCUMENT_SCHEMA = validator(portal_schema("normalized-input-4"))
PROJECT_SCHEMA = validator(portal_schema("normalized-input-6"))


def validate_documents(documents, records):
    """Check that document facts are internally consistent with the bound graph."""
    from ..configuration import CONFIG_PATH
    from ..documents import headings, parse_reference

    files = {}
    for row in documents["files"]:
        raw = row["text"].encode("utf-8")
        key = row["source"], row["path"]
        if (key in files or len(raw) != row["size"] or sha256(raw).hexdigest() != row["sha256"]
                or row["text"].startswith("\ufeff")):
            raise ValueError("Inconsistent bound document bytes")
        files[key] = row
    if list(files) != sorted(files):
        raise ValueError("Unordered bound documents")
    # Configuration declarations (M3.5) precede item declarations in evaluation order.
    project = documents.get("project", ())
    sources = [entry["source"] for entry in project]
    if sources != sorted(set(sources)):
        raise ValueError("Unordered project document declarations")
    expected = [(None, index, value, {"source": entry["source"], "path": CONFIG_PATH})
                for entry in project for index, value in enumerate(entry["references"])]
    expected += [(entry["record"]["id"], index, value, entry["location"])
                 for entry in records for index, value in enumerate(entry["record"].get("documents", ()))]
    rows = documents["references"]
    if len(rows) != len(expected):
        raise ValueError("Document references differ from declarations")
    used = set()
    for row, (identity, index, value, place) in zip(rows, expected):
        path, fragment, reason = parse_reference(place["path"], value)
        if identity is None and "#" in value:
            path, fragment, reason = None, None, "invalid"
        key = row["source"], row["path"]
        if (("origin" in row) != (identity is None)
                or (row.get("artifact"), row["index"], row["reference"], row["source"]) != (
                identity, index, value, place["source"])
                or (row["path"], row["fragment"]) != (path, fragment)
                or (reason is not None and (row["state"], row["reason"]) != ("target_unavailable", reason))
                or (row["state"] == "resolved") != (row["reason"] is None)
                or (row["state"] == "section_missing") != (row["reason"] == "section_missing")):
            raise ValueError("Inconsistent document reference fact")
        if row["state"] != "target_unavailable":
            if key not in files:
                raise ValueError("Resolved document reference lacks bound bytes")
            used.add(key)
            slugs = {heading.slug for heading in headings(files[key]["text"])}
            if (fragment is not None and fragment in slugs) != (row["state"] == "resolved" and fragment is not None):
                raise ValueError("Inconsistent document section resolution")
        elif key in files:
            raise ValueError("Unavailable document reference has bound bytes")
    if used != files.keys():
        raise ValueError("Bound document is not selected by a declaration")
    return sum(row["state"] != "resolved" for row in rows)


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
    documents = data.get("documents") if data.get("input_version") in (4, 6) else None
    {2: SCHEMA, 4: DOCUMENT_SCHEMA, 6: PROJECT_SCHEMA}.get(data.get("input_version"), SCHEMA).validate(data)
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
    if data["catalogue"] != catalogue(documents=documents is not None):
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
        unresolved = 0 if documents is None else validate_documents(documents, graph["artifacts"])
        if evaluation["summary"]["artifacts"] != len(records):
            raise ValueError("Portal graph and summary counts disagree")
    else:
        records = {}
        unresolved = 0
        if documents is not None:
            raise ValueError("Document facts require an engineering graph")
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
            document_warnings = unresolved if severity == "warning" else 0
            if (sum(row["violations_by_severity"][severity] for row in data["results"]) + document_warnings
                    != evaluation["summary"][bucket]):
                raise ValueError("Complete severity totals differ from authoritative policy results")
        if sum(row["summary"]["waived"] for row in data["results"]) != evaluation["summary"]["waived"]:
            raise ValueError("Complete waiver total differs from authoritative policy results")
    validate_scope(diagnostics, data["diagnostic_scope"], records, usage_by_key, ledger)
    return freeze(data)
