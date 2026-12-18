"""Independently reconstruct staged viewer populations from digest-bound data."""

from contextlib import ExitStack
from hashlib import sha256

from ..report import render_json
from .canonical import json_value, read_json
from ..documents import title_of
from .data import ASSEMBLY_LIMIT, BOOTSTRAP_LIMIT, PART_SIZE, REVISIONS, SCHEMAS, SHARD_LIMIT, document_key
from .inventory import path_parts
from .trace_data import verify_trace


def _read(root, name, inventory, limit, visited):
    parts = path_parts(name)
    entry = inventory.get(name)
    if entry is None or name in visited or not 1 <= entry.size <= limit:
        raise ValueError("Missing, repeated or oversized portal projection entry")
    with ExitStack() as stack:
        parent = root
        for part in parts[:-1]:
            parent = stack.enter_context(parent.directory(part))
        with parent.file(parts[-1]) as (stream, info):
            if info.st_nlink != 1 or info.st_size != entry.size:
                raise ValueError("Projection entry no longer has the verified identity")
            raw = stream.read(entry.size + 1)
    if len(raw) != entry.size or sha256(raw).hexdigest() != entry.sha256:
        raise ValueError("Projection bytes differ from the inventory")
    visited.add(name)
    return raw


def _decode(raw, kind, generation, revision):
    document = json_value(read_json(raw))
    SCHEMAS[revision].validate(document)
    if (render_json(document) != raw or document["kind"] != kind
            or document["generation_id"] != generation or document["schema_version"] != revision):
        raise ValueError("Projection kind, generation or encoding changed")
    return document


def _assemble(descriptor, root, inventory, generation, visited, revision):
    expected_size = descriptor["row_size"]
    size = 0
    data = bytearray()
    for ordinal, part in enumerate(descriptor["parts"]):
        expected_path = f'parts/{generation}/{descriptor["row_sha256"]}/{ordinal:02d}.bin'
        budget = min(PART_SIZE, expected_size - size)
        if (part["ordinal"] != ordinal or part["offset"] != size or part["path"] != expected_path
                or budget <= 0 or budget != part["size"]):
            raise ValueError("Invalid portal assembly part order")
        payload = _read(root, part["path"], inventory, PART_SIZE, visited)
        if len(payload) != budget or sha256(payload).hexdigest() != part["sha256"]:
            raise ValueError("Changed portal assembly part")
        data.extend(payload)
        size += len(payload)
    if (not SHARD_LIMIT < size == expected_size <= ASSEMBLY_LIMIT
            or len(descriptor["parts"]) != descriptor["part_count"]
            or sha256(data).hexdigest() != descriptor["row_sha256"]):
        raise ValueError("Portal assembly does not match the authorized row")
    document = _decode(data, descriptor["row_kind"], generation, revision)
    kind = document["kind"]
    if kind in {"artifact", "diagnostic", "adjacency", "search", "document"}:
        member = {"artifact": "records", "diagnostic": "records", "adjacency": "tuples",
                  "search": "fields", "document": "documents"}[kind]
        if len(document[member]) != 1:
            raise ValueError("A portal assembly must contain one logical row")
        row = document[member][0]
        if kind == "artifact":
            key = row["record"]["id"]
        elif kind == "document":
            key = document_key(row)
        else:
            key = str(row[{"diagnostic": "ordinal", "adjacency": "source", "search": "id"}[kind]])
    else:
        key = "waivers" if kind == "waiver" else kind
    if key != descriptor["record_key"]:
        raise ValueError("Assembled portal row identity changed")
    return document


def verify_projection(root, proof, entries):
    """Match bootstrap facts and each available exact population to the proof."""
    inventory = {row.path: row for row in entries}
    generation = sha256(render_json(proof)).hexdigest()
    semantic = proof["input"]
    visited = set()
    revision = REVISIONS.get(proof["domain"], "0.1")
    bootstrap = _decode(_read(root, "portal.json", inventory, BOOTSTRAP_LIMIT, visited),
                        "bootstrap", generation, revision)
    if bootstrap["facts"] != semantic["facts"] or bootstrap["mode"] != semantic["mode"]:
        raise ValueError("Bootstrap differs from authorized generation facts")
    descriptors = list(bootstrap["directory"])
    artifacts = {}
    locators = {}
    diagnostics = {}
    edges = set()
    rules = None
    waivers = None
    documents = {}
    while descriptors:
        descriptor = descriptors.pop()
        path = descriptor["path"]
        kind = descriptor["kind"]
        expected = inventory.get(path)
        if (expected is None or path != f'data/{descriptor["sha256"]}.json'
                or expected.size != descriptor["size"] or expected.sha256 != descriptor["sha256"]):
            raise ValueError("Portal directory entry does not bind to inventory")
        document = _decode(_read(root, path, inventory, SHARD_LIMIT, visited), kind, generation, revision)
        if kind == "assembly":
            document = _assemble(document, root, inventory, generation, visited, revision)
            kind = document["kind"]
        if kind == "directory":
            descriptors.extend(document["children"])
        elif kind == "artifact":
            for slot, entry in enumerate(document["records"]):
                identity = entry["record"]["id"]
                if identity in artifacts:
                    raise ValueError("Repeated projected artifact")
                artifacts[identity] = entry
                locators[identity] = descriptor, slot
        elif kind == "adjacency":
            for edge in document["tuples"]:
                identity = edge["source"], edge["type"], edge["target"]
                if identity in edges:
                    raise ValueError("Repeated projected relationship")
                edges.add(identity)
        elif kind == "diagnostic":
            for entry in document["records"]:
                ordinal = entry["ordinal"]
                if ordinal in diagnostics:
                    raise ValueError("Repeated projected diagnostic ordinal")
                diagnostics[ordinal] = entry["record"], entry["scope"]
        elif kind == "document":
            for row in document["documents"]:
                identity = row["source"], row["path"]
                if identity in documents:
                    raise ValueError("Repeated projected document")
                documents[identity] = row
        elif kind == "rule" and rules is None:
            rules = tuple(document[key] for key in ("catalogue", "settings", "results"))
        elif kind == "waiver" and waivers is None:
            waivers = document["declarations"], document["usage"]
        else:
            raise ValueError("Unrecognized or repeated projected population")

    expected_waivers = None if semantic["waivers"] is None else (
        semantic["waivers"], semantic["waiver_usage"],
    )
    if rules != tuple(semantic[key] for key in ("catalogue", "settings", "results")) or waivers != expected_waivers:
        raise ValueError("Rule or waiver population differs from the generation proof")
    expected_artifacts = {entry["record"]["id"]: entry for entry in (semantic["graph"] or {}).get("artifacts", ())}
    expected_edges = {(identity, edge["type"], edge["target"]) for identity, entry in expected_artifacts.items()
                      for edge in entry["record"].get("relationships", ())}
    expected_diagnostics = dict(enumerate(zip(semantic["diagnostics"], semantic["diagnostic_scope"], strict=True)))
    if artifacts != expected_artifacts or edges != expected_edges or diagnostics != expected_diagnostics:
        raise ValueError("Projected artifact, relationship or diagnostic population changed")
    bound = {(row["source"], row["path"]): row for row in semantic.get("documents", {}).get("files", ())}
    if documents.keys() != bound.keys() or any(
        sha256(row["text"].encode("utf-8")).hexdigest() != bound[key]["sha256"]
        or len(row["text"].encode("utf-8")) != bound[key]["size"]
        or row["title"] != title_of(row["text"], row["path"])
        for key, row in documents.items()
    ):
        raise ValueError("Projected document population differs from the generation proof")
    if revision != "0.1":
        coverage = semantic["coverage"]
        if bootstrap["global_coverage"] != (coverage["global"] if coverage is not None else None):
            raise ValueError("Traceability summary differs from proof")
        pointer = bootstrap["traceability_index"]
        if (pointer is None) != (coverage is None):
            raise ValueError("Traceability index availability differs from proof")
        if pointer is not None:
            def read_trace(descriptor, kind, budget):
                path = descriptor["path"]
                expected = inventory.get(path)
                if (expected is None or expected.size != descriptor["size"]
                        or expected.sha256 != descriptor["sha256"]):
                    raise ValueError("Traceability pointer differs from inventory")
                return _decode(_read(root, path, inventory, budget, visited), kind, generation, revision)

            verify_trace(semantic, locators, pointer, read_trace)
    if any(path.startswith(("data/", "parts/", "trace/")) and path not in visited for path in inventory):
        raise ValueError("Unreachable portal projection bytes")
    return visited
