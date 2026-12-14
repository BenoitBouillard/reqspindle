"""Bounded ordinal traceability index shared by the stage writer and verifier."""

from hashlib import sha256

from ..report import render_json

LANES = {
    "records": ("ordinal",),
    "requirement": ("ordinal",),
    "verifies": ("requirement", "test"),
    "allocates": ("requirement", "target"),
    "scopes": ("artifact", "seed"),
    "descendants": ("parent", "child"),
}
LANE_ORDER = {lane: index for index, lane in enumerate(LANES)}
TARGET_SIZE = 1024 * 1024
HARD_LIMIT = 16 * TARGET_SIZE


def row_key(lane, row):
    key = [row[field] for field in LANES[lane]]
    return key if len(key) == 2 else [key[0], 0]


def bare(row):
    return {key: value for key, value in row.items() if key != "requirement_id"}


def trace_lanes(semantic, locators):
    """Derive canonical lane rows from committed facts and verified record locations."""
    records = [entry["record"] for entry in semantic["graph"]["artifacts"]]
    ordinals = {record["id"]: index for index, record in enumerate(records)}
    lanes = {lane: [] for lane in LANES}
    for record in records:
        identity = record["id"]
        source = ordinals[identity]
        locator, slot = locators[identity]
        lanes["records"].append({"ordinal": source, "slot": slot, "artifact": locator})
        if record["type"] == "requirement":
            lanes["scopes"].append({"artifact": source, "seed": source})
        for edge in record.get("relationships", ()):
            target = ordinals[edge["target"]]
            match edge["type"]:
                case "allocated_to":
                    lanes["allocates"].append({"requirement": source, "target": target})
                    lanes["scopes"].append({"artifact": target, "seed": source})
                case "verifies":
                    lanes["scopes"].append({"artifact": source, "seed": target})
                case "derives_from":
                    lanes["descendants"].append({"parent": target, "child": source})
                case "addresses" | "involves" | "mitigates":
                    lanes["scopes"].append({"artifact": target, "seed": source})
                case "documents" if records[target]["type"] == "requirement":
                    lanes["scopes"].append({"artifact": source, "seed": target})

    for fact, policy, authority in zip(semantic["coverage"]["requirements"],
                                       semantic["coverage_policy"],
                                       semantic["traceability_facts"], strict=True):
        ordinal = ordinals[fact["requirement_id"]]
        usage = bare(policy)
        if usage["waiver_identity"] is not None:
            usage["waiver_identity"] = ordinals[usage["waiver_identity"]["artifact"]]
        lanes["requirement"].append({"ordinal": ordinal, "fact": bare(fact), "policy": usage,
                                     "method_mask": authority["method_mask"]})
        for link in authority["verifies"]:
            lanes["verifies"].append({"requirement": ordinal, "test": ordinals[link["test_id"]],
                                      "eligible": link["eligible"]})
    for lane, rows in lanes.items():
        rows.sort(key=lambda row: row_key(lane, row))
    return lanes


def write_trace(semantic, locators, wrap, sink, schema):
    def emit(document):
        schema.validate(document)
        raw = render_json(document)
        if len(raw) > HARD_LIMIT:
            raise ValueError("Traceability shard exceeds byte budget")
        return sink.write(f"trace/{sha256(raw).hexdigest()}.json", raw).wire()

    def batches(values, make):
        batch = []
        shell_size = len(render_json(make([])))
        size = shell_size
        for row in values:
            row_size = len(render_json(row)) - 1
            if batch and size + row_size + 1 > TARGET_SIZE:
                yield batch
                batch = []
                size = shell_size
            size += row_size + bool(batch)
            batch.append(row)
        if batch:
            yield batch

    pointers = []
    for lane, rows in trace_lanes(semantic, locators).items():
        def leaf(batch):
            return wrap("traceability", lane=lane, rows=batch)

        for batch in batches(rows, leaf):
            pointers.append({"lane": lane, "first": row_key(lane, batch[0]),
                             "last": row_key(lane, batch[-1]), **emit(leaf(batch))})

    def index(partitions=(), children=()):
        return wrap("traceability-index", partitions=list(partitions), children=list(children))

    member = "partitions"
    while len(render_json(index(**{member: pointers}))) > TARGET_SIZE:
        parents = []
        for lane in LANES:
            selected = (pointer for pointer in pointers if pointer["lane"] == lane)

            def page(batch):
                return index(**{member: batch})

            for batch in batches(selected, page):
                parents.append({"lane": lane, "first": batch[0]["first"],
                                "last": batch[-1]["last"], **emit(page(batch))})
        pointers = parents
        member = "children"
    return emit(index(**{member: pointers}))


def verify_trace(semantic, locators, root, read):
    expected = trace_lanes(semantic, locators)
    cursor = ((lane, row) for lane, rows in expected.items() for row in rows)

    def node(pointer, kind):
        if pointer["path"] != f'trace/{pointer["sha256"]}.json':
            raise ValueError("Traceability pointer has inconsistent path")
        return read(pointer, kind, HARD_LIMIT)

    def visit(pointer, parent_range=None):
        document = node(pointer, "traceability-index")
        leaves, children = document["partitions"], document["children"]
        entries = leaves or children
        if parent_range is not None:
            lane, first, last = parent_range
            if (not entries or entries[0]["first"] != first or entries[-1]["last"] != last
                    or any(entry["lane"] != lane for entry in entries)):
                raise ValueError("Traceability child range changed")
        prior = None
        for entry in entries:
            lane = entry["lane"]
            first, last = entry["first"], entry["last"]
            if first > last or (prior is not None and prior >= (LANE_ORDER[lane], first)):
                raise ValueError("Traceability ranges are unordered or overlapping")
            prior = LANE_ORDER[lane], last
        for entry in entries:
            lane, first, last = entry["lane"], entry["first"], entry["last"]
            if children:
                visit(entry, (lane, first, last))
                continue
            leaf = node(entry, "traceability")
            rows = leaf["rows"]
            if (leaf["lane"] != lane or row_key(lane, rows[0]) != first
                    or row_key(lane, rows[-1]) != last):
                raise ValueError("Traceability leaf range changed")
            for row in rows:
                if next(cursor, None) != (lane, row):
                    raise ValueError("Traceability population differs from proof")

    visit(root)
    if next(cursor, None) is not None:
        raise ValueError("Traceability population is incomplete")
