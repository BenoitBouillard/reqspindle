"""RSP-TST-288 restitution vectors with an independent rendition reader."""

from argparse import Namespace
import csv
import errno
import io
import json
import shutil
import subprocess
import sys

import pytest

from reqspindle import federated_trace
from reqspindle.schema import VERSIONED_SCHEMAS, validator
from reqspindle.traceability import FACETS, cli_scope, command

from test_collection import candidate_fixture, requirement, roots, write_requirements

HEADER = (
    "traceability_version", "record", "scope", "outcome", "collection_complete",
    "projection", "coverage", "records", "requirement_id", "requirement_source",
    "target_id", "target_source", "relationship", "count", "details",
)


def complete(raw, fmt):
    """Reject partial renditions even when the process exit could be qualified."""
    if not raw.endswith(b"\n"):
        raise ValueError("Missing terminator")
    text = raw.decode("utf-8", "strict")
    if fmt == "json":
        result = json.loads(text)
        if result.get("traceability_version") != "0.2":
            raise ValueError("Incorrect version")
        validator(VERSIONED_SCHEMAS["traceability", "0.2"]).validate(result)
        return result
    if fmt == "csv":
        data = list(csv.reader(io.StringIO(text, newline=""), strict=True))
        if (len(data) < 3 or tuple(data[0]) != HEADER or any(len(row) != len(HEADER) for row in data)
                or data[1][:2] != ["0.2", "metadata"] or data[-1][:2] != ["0.2", "end"]
                or data[1][2:8] != data[-1][2:8] or int(data[1][7]) != len(data) - 3
                or any(row[1] not in {"requirement", "relationship", "source_pair"} for row in data[2:-1])):
            raise ValueError("Invalid CSV framing")
        result = json.loads(data[1][-1])
        fields = (result["context"], result["outcome"], str(result["collection_complete"]).lower(),
                  result["projection"], result["coverage"])
        if list(fields) != data[1][2:7]:
            raise ValueError("CSV metadata disagrees with framing")
        for row in data[2:-1]:
            json.loads(row[-1])
        return result
    lines = text.split("\n")
    if (len(lines) < 5 or lines[0] != "Traceability result 0.2"
            or lines[-2] != f"End of traceability result (rows={len(lines) - 5})"
            or not lines[2].startswith("Metadata ") or any(not row.startswith("Row ") for row in lines[3:-2])):
        raise ValueError("Invalid text framing")
    result = json.loads(lines[2].removeprefix("Metadata "))
    if f'outcome {result["outcome"]}' not in lines[1]:
        raise ValueError("Text metadata disagrees with framing")
    for row in lines[3:-2]:
        json.loads(row.removeprefix("Row "))
    return result


@pytest.mark.parametrize("fmt", ["json", "csv", "text"])
def test_tst_288_restitution_rows(roots, project_factory, fmt):
    integration, members = roots
    candidate_fixture(integration, members)

    def cli(project, *options):
        return subprocess.run(
            [sys.executable, "-m", "reqspindle", "traceability", "--project", str(project),
             "--format", fmt, *options], capture_output=True, check=False,
        )

    def assert_blocking_policy(project):
        result = subprocess.run(
            [sys.executable, "-m", "reqspindle", "validate", "--project", str(project), "--format", "json"],
            capture_output=True, check=False,
        )
        assert (result.returncode, result.stderr) == (1, b""), result
        assert json.loads(result.stdout)["integrity"] == "valid"

    def reject(project, code, diagnostic, *options):
        result = cli(project, *options)
        assert (result.returncode, result.stdout) == (code, b"")
        assert diagnostic in result.stderr and str(project).encode() not in result.stderr

    def deliver(project, code, state, projection, coverage, *options):
        result = cli(project, *options)
        assert (result.returncode, result.stderr) == (code, b""), result
        data = complete(result.stdout, fmt)
        assert (data["outcome"], data["projection"], data["coverage"]) == (state, projection, coverage)
        assert data["collection_complete"] == (state not in {"collection_failed", "collection_invalid"})
        if coverage == "unavailable":
            assert data["global_coverage"] is None and data["scoped_coverage"] is None
            assert data.get("requirements") is None
            assert data["reason"] or state == "success"
        return data

    standalone = project_factory()
    standalone_requirement = standalone / "artifacts/health-check.md"
    standalone_requirement.write_text(
        standalone_requirement.read_text().replace("status: draft", "status: approved")
    )
    standalone_config = standalone / "reqspindle.yaml"
    with standalone_config.open("a") as stream:
        stream.write("\npolicies:\n  REQUIREMENT_WITHOUT_TEST_COVERAGE: {severity: error}\n")
    # Policies are supported starting at configuration version 0.2.
    standalone_config.write_text(standalone_config.read_text().replace('config_version: "0.1"', 'config_version: "0.2"'))
    assert_blocking_policy(standalone)
    success = cli(standalone, "--coverage")
    assert (success.returncode, success.stderr) == (0, b""), success
    assert success.stdout.endswith(b"\n")
    if fmt == "json":
        assert json.loads(success.stdout)["traceability_version"] == "0.1"
    if fmt == "csv":
        assert list(csv.reader(io.StringIO(success.stdout.decode(), newline=""), strict=True))[0][0] == "record_kind"
    reject(standalone, 2, b"usage", "--id", "invalid")
    reject(standalone, 1, b"Selected artifact was not found", "--id", "DEMO-REQ-099")
    raw = standalone_config.read_bytes()
    standalone_config.write_bytes(b"bad: [")
    reject(standalone, 1, b"complete valid engineering graph")
    standalone_config.write_bytes(raw)
    shutil.rmtree(standalone / ".git")
    reject(standalone, 2, b"could not complete project evaluation")

    with (members["first"] / "reqspindle.yaml").open("a") as stream:
        stream.write("\npolicies:\n  REQUIREMENT_WITHOUT_TEST_COVERAGE: {severity: error}\n")
    assert_blocking_policy(integration)
    full = deliver(integration, 0, "success", "authoritative", "authoritative")
    assert full["global_coverage"]["assessed"] == 4
    empty = deliver(integration, 0, "success", "authoritative", "authoritative", "--namespace", "NONE")
    assert empty["scoped_coverage"]["assessed"] == 0
    if fmt == "json":
        assert empty["requirements"] == []

    firmware = members["third"]
    local = deliver(firmware, 0, "success", "observed", "unavailable")
    if fmt == "json":
        assert local["observed_requirements"][0]["targets"][0]["id"] == "FW-TST-001"
    deliver(firmware, 1, "unavailable", "observed", "unavailable", "--coverage")
    deliver(firmware, 1, "unavailable", "unavailable", "unavailable", "--matrix", "source-verification")
    deliver(firmware, 1, "unavailable", "unavailable", "unavailable", "--id", "SYS-REQ-001")
    reject(firmware, 1, b"known artifact selection", "--id", "FW-REQ-099")
    reject(integration, 2, b"declared --source", "--source", "unknown")
    reject(firmware, 2, b"declared --source", "--source", "third")

    duplicate = requirement("FW-REQ-001")
    write_requirements(firmware, [duplicate, duplicate.copy()])
    reject(integration, 1, b"valid engineering graph")
    write_requirements(firmware, [requirement("FW-REQ-001", relationships=[
        {"type": "derives_from", "target": "FW-REQ-099"},
    ])])
    reject(firmware, 1, b"valid engineering graph")
    (firmware / "records/selected.yaml").write_bytes(b"bad: [")
    reject(firmware, 1, b"valid engineering graph")
    deliver(integration, 1, "collection_invalid", "observed", "unavailable")
    deliver(integration, 1, "collection_invalid", "unavailable", "unavailable", "--id", "FW-REQ-099")
    shutil.rmtree(firmware)
    deliver(integration, 2, "collection_failed", "observed", "unavailable")
    (members["second"] / "records/selected.yaml").write_bytes(b"bad: [")
    deliver(integration, 2, "collection_failed", "observed", "unavailable")
    shutil.rmtree(members["first"])
    shutil.rmtree(members["second"])
    deliver(integration, 2, "collection_failed", "unavailable", "unavailable")


@pytest.mark.parametrize("fmt", ["json", "csv", "text"])
def test_tst_288_delivery_failures(roots, monkeypatch, fmt):
    integration, members = roots
    candidate_fixture(integration, members)
    shutil.rmtree(members["third"])
    options = Namespace(project=integration, id=None, include_descendants=False, source=None,
                        coverage=False, format=fmt, matrix=None, **dict.fromkeys(FACETS))
    scope = cli_scope(options)
    captured, errors = bytearray(), []

    def write(chunk):
        count = min(len(chunk), 113)
        captured.extend(chunk[:count])
        return count

    assert command(options, scope, write, errors.append) == 2
    assert not errors
    reference = bytes(captured)
    assert complete(reference, fmt)["outcome"] == "collection_failed"

    if fmt == "json":
        boundaries = (len(reference) // 2, len(reference) - 1)
    else:
        prefix = b"Row " if fmt == "text" else b'"0.2","relationship"'
        row_start = reference.index(prefix)
        data_row = reference.index(b"\n", row_start) + 1
        boundaries = (data_row, data_row + 6, len(reference) - 1)
    for allowed in boundaries:
        captured.clear()
        errors.clear()

        def interrupted(chunk):
            count = min(len(chunk), allowed - len(captured))
            if count == 0:
                raise BrokenPipeError()
            captured.extend(chunk[:count])
            return count

        assert command(options, scope, interrupted, errors.append) == 2
        assert bytes(captured) == reference[:allowed]
        assert errors == ["Traceability output could not be delivered."]
        with pytest.raises((ValueError, csv.Error)):
            complete(captured, fmt)

    captured.clear()
    errors.clear()
    original = federated_trace.deliver_query

    def fail_disk(*args, **kwargs):
        raise OSError(errno.ENOSPC, "controlled stage exhaustion")

    with monkeypatch.context() as scoped:
        scoped.setattr(federated_trace, "TemporaryFile", fail_disk)
        assert command(options, scope, write, errors.append) == 2
    assert not captured and errors == ["Traceability output could not be delivered."]
    errors.clear()
    assert command(options, scope, lambda _chunk: 0, errors.append) == 2
    assert not captured and errors == ["Traceability output could not be delivered."]

    def fail_flush():
        raise OSError(errno.EIO, "controlled stdout flush failure")

    errors.clear()
    monkeypatch.setattr(federated_trace, "deliver_query", lambda *args: original(*args, flush=fail_flush))
    assert command(options, scope, write, errors.append) == 2
    assert bytes(captured) == reference
    assert errors == ["Traceability output could not be delivered."]


def test_representable_export_exceeds_old_ceiling(roots):
    """M5-IMPL-F03 uses one real, bounded-input export above the former ceiling."""
    integration, members = roots
    candidate_fixture(integration, members)
    text = "x" * (2 * 1024 * 1024)
    write_requirements(members["second"], [
        {"id": "SRV-CMP-001", "type": "component", "title": text, "status": "approved",
         "description": "Shared allocation target."},
    ])
    write_requirements(members["third"], [])
    write_requirements(members["first"], [
        requirement(f"SYS-REQ-{index:03}", relationships=[{"type": "allocated_to", "target": "SRV-CMP-001"}])
        for index in range(1, 131)
    ])
    options = Namespace(project=integration, id=None, include_descendants=False, source=None,
                        coverage=False, format="json", matrix="requirement-to-allocation",
                        **dict.fromkeys(FACETS))
    size, tail, errors = 0, b"", []

    def write(chunk):
        nonlocal size, tail
        size += len(chunk)
        tail = bytes(chunk[-2:])
        return len(chunk)

    assert command(options, cli_scope(options), write, errors.append) == 0
    assert not errors and size > 256 * 1024 * 1024
    assert tail == b"}\n"
