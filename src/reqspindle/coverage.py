"""Authoritative structural coverage calculated from a resolved acyclic graph."""

from dataclasses import dataclass

METHOD_MASK = {"manual": 1, "automated": 2}
METHOD_BUCKET = ("uncovered", "manual_only", "automated_only", "both")
BATCH_SIZE = 256


def ratio(assessed, covered):
    percent = None
    if assessed:
        hundredths, remainder = divmod(10_000 * covered, assessed)
        hundredths += 2 * remainder >= assessed
        percent = f"{hundredths // 100}.{hundredths % 100:02d}"
    return {"state": "applicable" if assessed else "not_applicable",
            "assessed": assessed, "covered": covered, "percent": percent}


@dataclass(frozen=True)
class RequirementCoverage:
    status: str
    tests: tuple[tuple[str, bool], ...]
    mask: int
    descendants: tuple[int, int]

    @property
    def assessed(self):
        return self.status == "approved"

    @property
    def missing_reason(self):
        if self.mask or not self.assessed:
            return None
        return "ineligible_only" if self.tests else "no_test_links"

    def projection(self, identity):
        return {
            "requirement_id": identity, "assessed": self.assessed,
            "direct_covered": bool(self.mask),
            "eligible_test_count": sum(eligible for _, eligible in self.tests),
            "missing_reason": self.missing_reason,
            "descendant_coverage": ratio(*self.descendants),
        }


def aggregate(facts):
    excluded = dict.fromkeys(("draft", "in_review", "obsolete"), 0)
    missing = dict.fromkeys(("no_test_links", "ineligible_only"), 0)
    methods = dict.fromkeys(METHOD_BUCKET, 0)
    assessed = covered = 0
    for fact in facts:
        if fact.assessed:
            assessed += 1
            covered += bool(fact.mask)
            methods[METHOD_BUCKET[fact.mask]] += 1
            if reason := fact.missing_reason:
                missing[reason] += 1
        else:
            excluded[fact.status] += 1
    return {**ratio(assessed, covered), "uncovered": assessed - covered,
            "excluded": excluded, "missing": missing, "methods": methods}


def descendant_counts(requirements, masks, parents_first):
    ids = list(requirements)
    ordinal = {identity: index for index, identity in enumerate(ids)}
    approved = [index for index, record in enumerate(requirements.values())
                if record["status"] == "approved"]
    parents = [[ordinal[edge["target"]] for edge in record.get("relationships", ())
                if edge["type"] == "derives_from"] for record in requirements.values()]
    order = [ordinal[identity] for identity in reversed(parents_first)]
    assessed_counts = [0] * len(ids)
    covered_counts = [0] * len(ids)
    for start in range(0, len(approved), BATCH_SIZE):
        batch = approved[start:start + BATCH_SIZE]
        reached = [0] * len(ids)
        covered = 0
        self_bits = {}
        for bit, member in enumerate(batch):
            flag = 1 << bit
            self_bits[member] = flag
            if masks[ids[member]]:
                covered |= flag
        for member in order:
            descendants = reached[member]
            assessed_counts[member] += descendants.bit_count()
            covered_counts[member] += (descendants & covered).bit_count()
            inclusive = descendants | self_bits.get(member, 0)
            for parent in parents[member]:
                reached[parent] |= inclusive
    return dict(zip(ids, zip(assessed_counts, covered_counts)))


def compute_coverage(graph, parents_first):
    records = {entry["record"]["id"]: entry["record"] for entry in graph["artifacts"]}
    requirements = {identity: record for identity, record in records.items()
                    if record["type"] == "requirement"}
    tests = {}
    masks = {}
    for identity in requirements:
        links = []
        mask = 0
        for link in graph["incoming"][identity]:
            source = records[link["source"]]
            if source["relationships"][link["edge_index"]]["type"] == "verifies":
                eligible = source["status"] == "approved"
                links.append((source["id"], eligible))
                if eligible:
                    mask |= METHOD_MASK[source["method"]]
        tests[identity] = tuple(sorted(links))
        masks[identity] = mask
    counts = descendant_counts(requirements, masks, parents_first)
    return {identity: RequirementCoverage(record["status"], tests[identity],
                                          masks[identity], counts[identity])
            for identity, record in requirements.items()}


def project_coverage(facts):
    return {"global": aggregate(facts.values()),
            "requirements": [fact.projection(identity) for identity, fact in facts.items()]}
