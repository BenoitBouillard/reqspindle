"""Assertions for versioned output from the installed public commands."""

import json

from reqspindle.schema import VERSIONED_SCHEMAS, validator


def payload(process, command, status):
    kind, revision = {"validate": ("report", "0.2"), "rules": ("rules", "0.1"),
                      "policies": ("policies", "0.1")}[command]
    assert process.returncode == status, (process.stdout, process.stderr)
    assert process.stderr == b""
    data = json.loads(process.stdout)
    assert data[f"{kind}_version"] == revision
    assert data["status"] == ("success", "invalid", "failure")[status]
    validator(VERSIONED_SCHEMAS[kind, revision]).validate(data)
    expected_bytes = json.dumps(data, ensure_ascii=False, sort_keys=True,
                                allow_nan=False, separators=(",", ":")) + "\n"
    assert process.stdout == expected_bytes.encode("utf-8")
    return data
