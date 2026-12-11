"""Write checked, byte-comparable output from the installed M2 executable."""

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import sysconfig

from reqspindle.schema import VERSIONED_SCHEMAS, validator


def main():
    output = Path(sys.argv[1]).resolve()
    fixture = output.parent / "m2-comparison-fixture"
    fixture.mkdir(parents=True)
    output.mkdir(exist_ok=True)
    (fixture / "data").mkdir()
    config = ('config_version: "0.2"\nproject: Équivalence\nsources:\n'
              '  - {key: fixture, path: ., namespaces: [SYS], include: ["*/*.yaml"]}\n'
              'policies: {REQUIREMENT_WITHOUT_ALLOCATION: {severity: error}}\n'
              'waivers:\n  - {rule: REQUIREMENT_WITHOUT_ALLOCATION, artifact: SYS-REQ-001, rationale: "É"}\n')
    (fixture / "reqspindle.yaml").write_bytes(config.encode())
    records = [{
        "id": "SYS-REQ-001", "type": "requirement", "title": "Café", "status": "approved",
        "description": "Ligne",
    }]
    # The fixture filename is ASCII so macOS Unicode normalization cannot
    # change the Git tree. Authored Unicode stays covered by byte comparison.
    artifacts = fixture / "data" / "entry.yaml"

    def write_records():
        artifacts.write_bytes(json.dumps({"schema_version": "0.1", "artifacts": records},
                                         ensure_ascii=False).encode() + b"\n")

    write_records()
    environment = dict(os.environ, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z",
                       GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")

    def git(*args):
        return subprocess.check_output(["git", "-C", str(fixture), *args],
                                       env=environment, text=True).strip()

    git("init", "--quiet", "--object-format=sha1")
    git("config", "maintenance.auto", "false")
    git("config", "gc.auto", "0")
    git("config", "core.autocrlf", "false")
    git("add", "--all")
    git("-c", "user.name=ReqSpindle Tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Byte comparison")
    commit = git("rev-parse", "HEAD")
    executable = Path(sysconfig.get_path("scripts")) / ("reqspindle.exe" if os.name == "nt" else "reqspindle")

    def invoke(command, name, expected, workspace=None):
        args = [str(executable), command, "--format", "json"]
        if command != "rules":
            args += ["--project", str(fixture)]
        result = subprocess.run(args, cwd=output.parent, capture_output=True)
        assert result.returncode == expected and not result.stderr, result
        data = json.loads(result.stdout)
        kind, revision = ("report", "0.2") if command == "validate" else (command, "0.1")
        validator(VERSIONED_SCHEMAS[kind, revision]).validate(data)
        assert result.stdout == (json.dumps(data, ensure_ascii=False, sort_keys=True,
                                            separators=(",", ":"), allow_nan=False) + "\n").encode()
        if workspace is not None:
            assert data["sources"] == [{"key": "fixture", "commit": commit, "workspace": workspace}]
        (output / (name + ".json")).write_bytes(result.stdout)

    invoke("rules", "rules", 0)
    invoke("policies", "policies", 0)
    invoke("validate", "validate-clean", 0, "clean")
    records.append({**records[0], "id": "SYS-REQ-002"})
    for record, target in zip(records, reversed(records)):
        record["relationships"] = [{"type": "derives_from", "target": target["id"]}]
    write_records()
    invoke("validate", "validate-cycle", 1, "dirty")
    artifacts.write_bytes(b"bad: [")
    invoke("validate", "validate-invalid", 1, "dirty")
    records[:] = [
        {"id": f"SYS-REQ-{number:03}", "type": "requirement", "title": "Café",
         "status": "approved", "description": "Ligne",
         "relationships": [{"type": "derives_from", "target": f"SYS-REQ-{number % 700 + 1:03}"}]}
        for number in range(1, 701)
    ]
    write_records()
    invoke("validate", "validate-clipped", 1, "dirty")
    clipped = json.loads((output / "validate-clipped.json").read_bytes())["diagnostics"][0]
    assert clipped["details"]["member_count"] == 700 and not clipped["details_complete"]
    artifacts.unlink()
    artifacts = fixture / "data" / "café.yaml"
    records[:] = [
        {"id": "SYS-REQ-001", "type": "requirement", "title": "Café", "status": "approved",
         "description": "Ligne", "relationships": [
             {"type": "allocated_to", "target": "SYS-CMP-002"},
             {"type": "allocated_to", "target": "SYS-CMP-001"},
         ]},
        *({"id": f"SYS-CMP-{n:03}", "type": "component", "title": "Composant",
           "status": "obsolete", "description": "Historique"} for n in (1, 2)),
    ]
    write_records()
    observed = next((fixture / "data").iterdir()).relative_to(fixture).as_posix()
    invoke("validate", "native-unicode", 0, "dirty")
    native_bytes = (output / "native-unicode.json").read_bytes()
    native = json.loads(native_bytes)
    assert {row["location"]["path"] for row in native["graph"]["artifacts"]} == {observed}
    tied = [row for row in native["diagnostics"] if row["code"] == "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"]
    assert [row["identity"]["relationship"]["target"] for row in tied] == ["SYS-CMP-001", "SYS-CMP-002"]
    assert tied[0]["location"] == tied[1]["location"] == {"source": "fixture", "path": observed}
    records.reverse()
    next(record for record in records if record["type"] == "requirement")["relationships"].reverse()
    write_records()
    invoke("validate", "native-permuted", 0, "dirty")
    assert (output / "native-permuted.json").read_bytes() == native_bytes
    native_evidence = {"logical_path": observed, "sources": native["sources"],
                       "hashes": {name: hashlib.sha256(native_bytes).hexdigest()
                                  for name in ("native-unicode.json", "native-permuted.json")}}
    (fixture / ".git" / "HEAD").write_bytes(b"ref: refs/heads/not-created\n")
    invoke("validate", "validate-failure", 2)
    hashes = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
              for path in sorted(output.glob("*.json")) if not path.name.startswith("native-")}
    metadata = {"revision": os.environ.get("GITHUB_SHA"), "fixture_commit": commit,
                "python": sys.version, "git": git("--version"), "platform": platform.platform(),
                "runner_image": os.environ.get("ImageVersion"), "hashes": hashes, "native": native_evidence}
    (output / "evidence.json").write_text(json.dumps(metadata, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
