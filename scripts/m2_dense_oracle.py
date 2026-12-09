"""Replay full schema, canonical bytes and reverse joins on a saved dense report."""

import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError, validators
from reqspindle.schema import FORMATS, REGISTRY, VERSIONED_SCHEMAS


def unique_items(validator, required, items, schema):
    # For well-typed reverse references, JSON equality is exactly equality
    # of the (string source, integer index) pair.
    if required and isinstance(items, list) and all(
        isinstance(item, dict) and set(item) == {"source", "edge_index"}
        and isinstance(item["source"], str) and type(item["edge_index"]) is int for item in items
    ):
        if len(items) != len({(item["source"], item["edge_index"]) for item in items}):
            yield ValidationError("Reverse references are not unique.")
    else:
        yield from Draft202012Validator.VALIDATORS["uniqueItems"](validator, required, items, schema)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("measurement", type=Path, help="JSONL measurement for this saved report")
    args = parser.parse_args()
    measured = json.loads(args.measurement.read_text(encoding="utf-8").splitlines()[-1])
    raw = args.report.read_bytes()
    report = json.loads(raw)
    schema_validator = validators.extend(Draft202012Validator, {"uniqueItems": unique_items})
    schema_validator(VERSIONED_SCHEMAS["report", "0.2"], registry=REGISTRY,
                     format_checker=FORMATS).validate(report)
    canonical = json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    assert raw == (canonical + "\n").encode()
    assert report["status"] == "success" and report["integrity"] == "valid"
    assert report["sources"] == measured["provenance"]
    graph = report["graph"]
    records = {row["record"]["id"]: row["record"] for row in graph["artifacts"]}
    assert list(records) == list(graph["incoming"]) == sorted(records)
    reverse_count = 0
    for target, refs in graph["incoming"].items():
        previous = ("", -1)
        for ref in refs:
            source, index = ref["source"], ref["edge_index"]
            assert previous < (source, index)
            previous = (source, index)
            assert records[source]["relationships"][index] == {"type": "derives_from", "target": target}
            reverse_count += 1
    assert len(records) == measured["artifacts"] == len(graph["artifacts"])
    assert reverse_count == measured["edges"] == sum(len(r.get("relationships", ())) for r in records.values())
    print(json.dumps({"producer_revision": measured["revision"], "fixture_sha256": measured["fixture_sha256"],
                      "stdout_sha256": hashlib.sha256(raw).hexdigest(),
                      "records": len(records), "edges": reverse_count, "schema_valid": True,
                      "canonical_bytes": True, "reverse_joins_valid": True}, sort_keys=True))


if __name__ == "__main__":
    main()
