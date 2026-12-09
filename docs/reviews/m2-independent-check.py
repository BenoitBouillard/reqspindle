"""Public-CLI review probe. Run with the M2 wheel's Python from the review tree."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sysconfig
from tempfile import TemporaryDirectory


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode()


def invoke(cwd, command, status, project=None):
    cli = Path(sysconfig.get_path("scripts")) / "reqspindle"
    args = [cli, command, "--format", "json"]
    if project:
        args += ["--project", project]
    result = subprocess.run(args, cwd=cwd, capture_output=True, check=False)
    assert (result.returncode, result.stderr) == (status, b""), result.stderr
    value = json.loads(result.stdout)
    assert result.stdout == canonical(value) + b"\n"
    return value, result.stdout


def reference_clip(full):
    """Use complete re-encoding and binary search over each specified prefix."""
    if len(canonical(full)) <= 65536:
        return full
    result = deepcopy(full)
    result["details_complete"] = False
    result["details"]["cycle_example"] = None
    if len(canonical(result)) <= 65536:
        return result
    for name in ("related_locations", "member_locations", "relationships", "members"):
        owner = result if name == "related_locations" else result["details"]
        full_list = owner[name]
        dependent = owner.get("member_locations") if name == "members" else None

        def prefix(count):
            owner[name] = full_list[:count]
            if dependent is not None:
                owner["member_locations"] = dependent[:count]
            return len(canonical(result))

        if prefix(0) > 65536:
            continue
        low, high = 0, len(full_list)
        while low < high:
            middle = (low + high + 1) // 2
            if prefix(middle) <= 65536:
                low = middle
            else:
                high = middle - 1
        prefix(low)
        return result
    raise AssertionError("Expected this fixture to have a representable core")


def requirement(identity, targets):
    return {"id": identity, "type": "requirement", "title": 'Café "雪"',
            "description": "Review fixture", "status": "approved",
            "relationships": [{"type": "derives_from", "target": target}
                              for target in targets]}


def main():
    with TemporaryDirectory(prefix="rsp-m2-review-") as directory:
        base = Path(directory)
        first = base / "first"
        second = base / "second"
        (first / "data").mkdir(parents=True)
        config = {"project": "Révision", "config_version": "0.2",
                  "sources": [{"key": "review", "path": ".", "namespaces": ["Q"],
                               "include": ["data/*.yaml"]}]}
        (first / "reqspindle.yaml").write_bytes(canonical(config))
        tracked = first / "data/café.yaml"

        def write(path, records):
            path.write_bytes(canonical({"schema_version": "0.1", "artifacts": records}))

        ids = sorted(f"Q-REQ-{number:03}" for number in range(1, 1201))
        # The independent fixture is a directed ring with a uniquely known witness.
        successors = ids[1:] + ids[:1]
        records = [requirement(source, [target]) for source, target in zip(ids, successors)]
        write(tracked, [requirement(ids[0], [])])
        for args in (("init", "-q"), ("config", "core.autocrlf", "false"),
                     ("add", "."), ("-c", "user.name=Review", "-c",
                      "user.email=review@example.invalid", "commit", "-qm", "Fixture")):
            subprocess.run(["git", *args], cwd=first, check=True, capture_output=True)
        shutil.copytree(first, second)
        clean, _ = invoke(base, "validate", 0, first)
        assert not clean["diagnostics"] and clean["sources"][0]["workspace"] == "clean"

        write(tracked, records)
        write(second / tracked.relative_to(first), list(reversed(records)))
        (second / "reqspindle.yaml").write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        for command, status in (("rules", 0), ("policies", 0), ("validate", 1)):
            data, actual = invoke(base, command, status, None if command == "rules" else first)
            _, other = invoke(second, command, status, None if command == "rules" else second)
            assert actual == other
        assert data["sources"][0]["workspace"] == "dirty"
        assert data["integrity"] == "invalid" and data["graph"] is None
        assert data["diagnostic_counts"] == {"detected": 1, "exported": 1, "omitted": 0}
        loc = {"source": "review", "path": "data/café.yaml"}
        full = {
            "code": "DECOMPOSITION_CYCLE", "severity": "error",
            "message": "Requirements form a decomposition cycle.",
            "artifact_id": ids[0], "location": loc, "related_locations": [loc] * (len(ids) - 1),
            "related_location_count": len(ids) - 1, "details_complete": True,
            "details": {
                "member_count": len(ids), "relationship_count": len(ids), "members": ids,
                "relationships": [{"source": source, "type": "derives_from", "target": target}
                                  for source, target in zip(ids, successors)],
                "member_locations": [{"artifact": identity, "location": loc} for identity in ids],
                "cycle_example": ids + [ids[0]],
            },
        }
        expected = reference_clip(full)
        assert data["diagnostics"] == [expected] and not expected["details_complete"]
        print("Clipped ring:", len(canonical(expected)), "bytes.",
              "Retained edges:", len(expected["details"]["relationships"]),
              "SHA-256 of reduced diagnostic:", hashlib.sha256(canonical(expected)).hexdigest())

        # A malformed eligible sibling and a selected symlink must never reach collection.
        (first / "data/bad.yaml").write_bytes(b"bad: [")
        (first / "data/unsafe.yaml").symlink_to(base / "outside.yaml")
        rejected, _ = invoke(base, "validate", 1, first)
        assert rejected["summary"]["files"] == rejected["summary"]["artifacts"] == 0
        assert rejected["integrity"] == "not_evaluated"
        assert [row["code"] for row in rejected["diagnostics"]] == ["PATH_UNSAFE"]
        assert invoke(base, "policies", 0, first)[1] == invoke(base, "policies", 0, second)[1]
        print("Three commands are byte-identical across equivalent roots. Discovery gate held.")


if __name__ == "__main__":
    main()
