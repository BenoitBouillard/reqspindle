"""Check and freeze the evaluator-owned handoff to the portal generator."""

from hashlib import sha256

from ..configuration import identity_key
from ..report import render_json
from ..rules import HYGIENE, POLICIES, catalogue
from ..schema import portal_schema, validator
from .canonical import freeze

SCHEMA = validator(portal_schema("normalized-input-1"))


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
        for index, (_, target) in enumerate(tuples):
            if target not in incoming:
                raise ValueError("Missing normalized relationship endpoint")
            incoming[target].append({"source": key, "edge_index": index})
    if incoming != graph["incoming"]:
        raise ValueError("Inconsistent normalized incoming relationships")
    return records


def validate_scope(diagnostics, scope, records, waiver_keys):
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
            if identity_key(declaration) not in waiver_keys:
                raise ValueError("Unknown hygiene declaration")
        else:
            status = fact["original_lifecycle"]
            artifact = records.get(candidate["artifact"])
            if (candidate["rule"] != record["code"] or status != fact["context_key"]
                    or (artifact is not None and status != artifact["status"])):
                raise ValueError("Inconsistent adjudicated lifecycle")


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
    validate_scope(diagnostics, data["diagnostic_scope"], records, set(waivers))
    return freeze(data)
