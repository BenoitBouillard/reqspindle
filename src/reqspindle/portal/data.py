"""Canonical versioned shard layout for the static consultation payload."""

from hashlib import sha256

from ..report import render_json
from ..schema import portal_schema, validator
from .identity import (DOCUMENT_DOMAIN, FEDERATED_DOCUMENT_DOMAIN, FEDERATED_PROJECT_DOMAIN, FEDERATION_DOMAIN,
                       GENERATION_DOMAIN, ORDERED_FEDERATED_DOCUMENT_DOMAIN, ORDERED_FEDERATED_PROJECT_DOMAIN,
                       PROJECT_DOCUMENT_DOMAIN)
from .trace_data import write_trace

SHARD_TARGET = 256 * 1024
SHARD_LIMIT = 16 * 1024 * 1024
BOOTSTRAP_LIMIT = 8 * 1024 * 1024
ASSEMBLY_LIMIT = 64 * 1024 * 1024
PART_SIZE = 1024 * 1024
SCHEMAS = {revision: validator(portal_schema(f"portal-data-{revision}"))
           for revision in ("0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7")}
SCHEMA = SCHEMAS["0.2"]
REVISIONS = {GENERATION_DOMAIN: "0.2", FEDERATION_DOMAIN: "0.3",
             DOCUMENT_DOMAIN: "0.4", FEDERATED_DOCUMENT_DOMAIN: "0.5",
             PROJECT_DOCUMENT_DOMAIN: "0.6", FEDERATED_PROJECT_DOMAIN: "0.7",
             ORDERED_FEDERATED_DOCUMENT_DOMAIN: "0.5", ORDERED_FEDERATED_PROJECT_DOMAIN: "0.7"}


def document_key(row):
    return f'{row["source"]}:{row["path"]}'


def document_rows(proof, texts):
    """Searchable document rows in proof order; text is bound by the proof digest."""
    from ..documents import title_of

    return [{"source": row["source"], "path": row["path"],
             "title": title_of(texts[row["source"], row["path"]], row["path"]),
             "text": texts[row["source"], row["path"]]}
            for row in proof["input"].get("documents", {}).get("files", ())]


def write_portal_data(proof, generation, sink, texts=None):
    """Emit the available populations and a digest-addressed directory."""
    if sha256(render_json(proof)).hexdigest() != generation:
        raise ValueError("Portal data must bind to the exact generation proof")
    semantic = proof["input"]
    revision = REVISIONS[proof["domain"]]
    schema = SCHEMAS[revision]

    def wrap(kind, **data):
        return {"schema_version": revision, "generation_id": generation, "kind": kind, **data}

    def emit(document, key=None):
        schema.validate(document)
        raw = render_json(document)
        kind = document["kind"]
        if len(raw) > SHARD_LIMIT:
            if key is None or len(raw) > ASSEMBLY_LIMIT:
                raise ValueError("Portal projection exceeds the approved assembled row budget")
            digest = sha256(raw).hexdigest()
            parts = []
            for ordinal, offset in enumerate(range(0, len(raw), PART_SIZE)):
                chunk = raw[offset:offset + PART_SIZE]
                entry = sink.write(f"parts/{generation}/{digest}/{ordinal:02d}.bin", chunk)
                parts.append({"ordinal": ordinal, "offset": offset, **entry.wire()})
            return emit(wrap("assembly", record_key=key, row_kind=kind, row_size=len(raw),
                             row_sha256=digest, part_count=len(parts), parts=parts))
        digest = sha256(raw).hexdigest()
        entry = sink.write(f"data/{digest}.json", raw)
        return {**entry.wire(), "kind": kind}

    locators = {}

    def emit_batch(kind, member, rows, key=None):
        descriptor = emit(wrap(kind, **{member: rows}), key)
        if kind == "artifact":
            for slot, row in enumerate(rows):
                locators[row["record"]["id"]] = descriptor, slot
        return descriptor

    def partition(kind, member, values, identify=None):
        descriptors = []
        batch = []
        shell_size = len(render_json(wrap(kind, **{member: []})))
        size = shell_size
        for row in values:
            row_size = len(render_json(row)) - 1
            if batch and size + row_size + 1 > SHARD_TARGET:
                descriptors.append(emit_batch(kind, member, batch))
                batch = []
                size = shell_size
            if shell_size + row_size > SHARD_LIMIT:
                key = None if identify is None else identify(row)
                descriptors.append(emit_batch(kind, member, [row], key))
                continue
            size += row_size + bool(batch)
            batch.append(row)
        if batch:
            descriptors.append(emit_batch(kind, member, batch))
        return descriptors

    rows = ({"ordinal": ordinal, "record": record, "scope": scope}
            for ordinal, (record, scope) in enumerate(zip(
                semantic["diagnostics"], semantic["diagnostic_scope"], strict=True,
            )))
    directory = partition("diagnostic", "records", rows, lambda row: str(row["ordinal"]))
    graph = semantic["graph"]
    if graph is not None:
        directory += partition("artifact", "records", graph["artifacts"],
                               lambda row: row["record"]["id"])
        edges = ({"source": entry["record"]["id"], **edge}
                 for entry in graph["artifacts"] for edge in entry["record"].get("relationships", ()))
        directory += partition("adjacency", "tuples", edges)
    if "documents" in semantic:
        directory += partition("document", "documents", document_rows(proof, texts or {}), document_key)
    directory.append(emit(wrap("rule", catalogue=semantic["catalogue"],
                               settings=semantic["settings"], results=semantic["results"])))
    if semantic["waivers"] is not None:
        directory.append(emit(wrap("waiver", declarations=semantic["waivers"], usage=semantic["waiver_usage"]),
                              "waivers"))
    directory.sort(key=lambda descriptor: descriptor["path"])
    while len(render_json(directory)) > SHARD_TARGET:
        directory = partition("directory", "children", directory)
        directory.sort(key=lambda descriptor: descriptor["path"])
    trace = None if semantic["coverage"] is None else write_trace(semantic, locators, wrap, sink, schema)
    bootstrap = wrap("bootstrap", mode=semantic["mode"], facts=semantic["facts"], directory=directory,
                     traceability_index=trace, global_coverage=(
                         semantic["coverage"]["global"] if trace is not None else None))
    schema.validate(bootstrap)
    raw = render_json(bootstrap)
    if len(raw) > BOOTSTRAP_LIMIT:
        raise ValueError("Portal bootstrap exceeds the approved byte budget")
    return sink.write("portal.json", raw)
