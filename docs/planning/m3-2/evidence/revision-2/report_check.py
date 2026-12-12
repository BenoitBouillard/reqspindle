"""Draft wire-schema and constant failure-envelope proof."""
import copy
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).resolve().parents[2]/"next-id-report-0.1.schema.json"


def encoded(envelope):
    return json.dumps(envelope, ensure_ascii=False, separators=(",", ":")).encode()+b"\n"


def main():
    schema = json.loads(SCHEMA.read_text())
    Draft202012Validator.check_schema(schema)
    check = Draft202012Validator(schema)
    props = schema["properties"]
    caps = props["inspection"]["properties"]["limits"]["properties"]
    ins = {
        "scope": "selected_commit_snapshots", "complete": False,
        "working_tree": False, "index": False, "selected_commit_snapshots": False,
        "head": None, "head_state": "unavailable", "refs": None,
        "ref_inventory_complete": False, "omitted_ref_count": None,
        "config_exclusion": "skip_configuration_free_selected_snapshots",
        "skipped_configuration_free_snapshots": None,
        "limits": {k: {"maximum": v["properties"]["maximum"]["const"], "observed": None}
                   for k, v in caps.items()},
        "omitted_diagnostic_count": 0,
    }
    failure = {
        "report_version": "0.1", "status": "failure", "namespace": None, "artifact_type": None,
        "candidate_id": None, "max_observed": None, "inspection": ins,
        "diagnostics": [{"code": "REPORT_FAILED", "message": "Candidate report could not be completed."}],
        "advisory": props["advisory"]["const"],
    }
    ins["limits"]["report_diagnostics"]["observed"] = 1
    ins["limits"]["report_refs"]["observed"] = 0
    size = ins["limits"]["report_bytes"]
    size["observed"] = 0
    while size["observed"] != len(encoded(failure)):
        size["observed"] = len(encoded(failure))
    check.validate(failure)
    data = encoded(failure)
    assert len(data) < size["maximum"]
    invalid = copy.deepcopy(failure)
    invalid["candidate_id"] = "DENSE-REQ-001"
    assert not check.is_valid(invalid)
    invalid = copy.deepcopy(failure)
    invalid["inspection"]["complete"] = True
    assert not check.is_valid(invalid)
    print("minimum failure bytes", len(data), "cap", size["maximum"],
          "sha256", hashlib.sha256(data).hexdigest(),
          "negative mutations rejected: candidate_on_failure, impossible_stage_flags")
    Path(__file__).with_name("failure-example.json").write_bytes(data)


if __name__ == "__main__":
    main()
