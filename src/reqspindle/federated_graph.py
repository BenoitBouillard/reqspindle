"""Resolve a unified declaration index using the available ownership facts."""

from collections import defaultdict
import re

from .coverage import compute_coverage
from .decomposition import check_cycles
from .graph import Collection, ENDPOINTS
from .policies import PolicyGraph, evaluate_policies
from .report import location
from .schema import ARTIFACT_ID, TYPES


def namespace(identity):
    return identity.split("-", 1)[0]


class FederatedCollection(Collection):
    retain_unresolved = False

    def __init__(self, run):
        super().__init__(run, ())
        self.federation = run.federation
        self.local = self.federation.common.context == "federated-source"
        self.claims = defaultdict(list)
        self.unknown_claims = False
        for key, source in self.federation.sources.items():
            if source.config is None:
                self.unknown_claims = True
                continue
            for claim in source.config.source["namespaces"]:
                self.claims[claim].append(key)
        for claim, keys in sorted(self.claims.items()):
            if len(keys) > 1:
                run.integrity = "invalid"
                run.add("NAMESPACE_OWNERSHIP_CONFLICT", location(keys[0]),
                        related=[location(key) for key in keys[1:]], namespace=claim)

    def finding(self, code, loc, artifact_id, related=()):
        self.report.integrity = "invalid"
        super().finding(code, loc, artifact_id, related)

    def target_state(self, identity, kind, relation, target):
        error = self.edge_source_error(identity, kind, relation, target)
        if error:
            return "invalid", error
        _, target_kinds = ENDPOINTS[relation]
        if not any(re.fullmatch(TYPES[kind], target) for kind in target_kinds):
            return "invalid", "RELATION_ENDPOINT_INVALID"
        decls = self.index.get(target, ())
        owners = self.claims.get(namespace(target), ())
        if len(decls) > 1 or len(owners) > 1:
            return "ambiguous", None
        if decls and not decls[0].valid:
            return "invalid", None
        if len(self.claims.get(namespace(identity), ())) > 1:
            return "ambiguous", None
        if decls:
            return "resolved", None
        if self.local and not owners:
            return "external", None
        if self.federation.complete or (
            not self.unknown_claims and owners
            and self.federation.sources[owners[0]].outcome == "complete"
        ):
            return "missing", "RELATION_TARGET_MISSING"
        return "unavailable", None

    def edge_disposition(self, identity, kind, relation, target):
        state, error = self.target_state(identity, kind, relation, target)
        if state != "resolved":
            self.federation.edge_states.append({
                "artifact": identity, "source": self.index[identity][0].location["source"],
                "relationship": {"type": relation, "target": target}, "state": state,
            })
        return state, error


def evaluate_graph(run):
    federation = run.federation
    for source in federation.sources.values():
        for path, _, records in source.records:
            # Records without an identifiable ID leave the declaration set open.
            if source.outcome == "complete" and any(
                not isinstance(record, dict) or not isinstance(record.get("id"), str)
                or not re.fullmatch(ARTIFACT_ID, record["id"]) for record in records
            ):
                source.outcome, source.reason = "invalid_input", "ARTIFACT_SCHEMA_INVALID"

    collection = FederatedCollection(run)
    for key, source in federation.sources.items():
        if source.config is None:
            continue
        claims = source.config.source["namespaces"]
        for waiver in source.config.waivers:
            if namespace(waiver["artifact"]) not in claims:
                collection.finding("CONFIG_INVALID", location(key, "reqspindle.yaml"), waiver["artifact"])
        for path, version, records in source.records:
            collection.add(records, location(key, path), version, namespaces=claims)
            source.artifact_count += len(records)

    graph = collection.resolve()
    parents_first = check_cycles(graph, run)
    owners = {item["record"]["id"]: item["location"]["source"] for item in graph["artifacts"]}
    federation.dependencies = tuple(sorted({
        (owners[ref["source"]], owners[target])
        for target, refs in graph["incoming"].items() for ref in refs
        if owners[ref["source"]] != owners[target]
    }))
    federation.observed_graph = graph if graph["artifacts"] or federation.complete else None
    if run.integrity == "invalid" or not federation.complete:
        return
    run.integrity = "valid"
    local = federation.common.context == "federated-source"
    external = None
    if local:
        external = defaultdict(list)
        for edge in federation.edge_states:
            if edge["state"] == "external":
                external[edge["artifact"]].append(edge["relationship"])

    coverage = compute_coverage(graph, parents_first)
    policy_graph = PolicyGraph(graph)
    for key, source in federation.sources.items():
        usage = []
        rows, ledger, _ = evaluate_policies(
            policy_graph, run, coverage, configuration=source.config, owner=key,
            external=external, usage=usage,
        )
        source.policy_results = rows
        source.waiver_usage = tuple(usage)
        source.coverage_policy = ledger
    if not local:
        run.graph, run.coverage = graph, coverage
        run.coverage_policy = tuple(sorted(
            (row for source in federation.sources.values() for row in source.coverage_policy),
            key=lambda row: row["requirement_id"],
        ))
