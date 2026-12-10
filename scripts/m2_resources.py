"""Generate and measure deterministic M2 fixtures on a Unix evidence runner."""

import argparse
import hashlib
from importlib.metadata import distributions, version
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import sysconfig
import time

MIB = 1024 * 1024
EDGE_COUNT = 2_002_225
HEADER = b'schema_version: "0.1"\nartifacts:\n'


def artifact(identity, edges=()):
    record = (f'- id: X-REQ-{identity:03}\n  type: requirement\n  title: Requirement\n'
              '  status: approved\n  description: Fixture\n')
    if edges:
        record += "  relationships:\n"
        record += "".join(f'  - {{type: derives_from, target: X-REQ-{target:03}}}\n' for target in edges)
    return record.encode()


def config(root, rationale=0):
    config_file = root / "reqspindle.yaml"
    data = ('config_version: "0.2"\nproject: Resource fixture\nsources:\n'
            '  - {key: scale, path: ., namespaces: [X], include: ["artifacts/*.yaml", "artifacts/*.md"]}\n')
    if rationale:
        data += ('policies: {REQUIREMENT_WITHOUT_ALLOCATION: {severity: error}}\n'
                 'waivers:\n  - rule: REQUIREMENT_WITHOUT_ALLOCATION\n'
                 '    artifact: X-REQ-001\n    rationale: "' + 'é' * rationale + '"\n')
    config_file.write_bytes(data.encode())
    return config_file


def batches(directory, rows):
    stream = None
    size = MIB * 5
    index = 0
    count = 0
    try:
        for record in rows:
            if size + len(record) > MIB * 5:
                if stream:
                    stream.close()
                stream = (directory / f"{index:04}.yaml").open("wb")
                index += 1
                stream.write(HEADER)
                size = len(HEADER)
            stream.write(record)
            size += len(record)
            count += 1
    finally:
        if stream is not None:
            stream.close()
    return count


def generate(root, case):
    root.mkdir()
    folder = root / "artifacts"
    folder.mkdir()
    config_file = config(root, rationale=2_500_000 if case == "long-config" else 0)
    vertices = edges = groups = 0
    if case == "dense":
        vertices = 2002
        edges = sum(range(vertices)) - 776
        assert edges == EDGE_COUNT
        batches(folder, (artifact(i, range(1, i) if i < vertices else range(777, i))
                         for i in range(1, vertices + 1)))
    elif case in ("deep", "cycle", "groups"):
        vertices = {"deep": 5000, "cycle": 5000, "groups": 2002}[case]
        if case == "deep":
            batches(folder, (artifact(i, (i - 1,) if i > 1 else ()) for i in range(1, vertices + 1)))
            edges = vertices - 1
        elif case == "cycle":
            batches(folder, (artifact(i, (i - 1 if i > 1 else vertices,)) for i in range(1, vertices + 1)))
            edges, groups = vertices, 1
        else:
            batches(folder, (artifact(i, (i + 1 if i % 2 else i - 1,)) for i in range(1, vertices + 1)))
            edges, groups = vertices, vertices // 2
    elif case.startswith("count-"):
        vertices = 10_000 if case.endswith("exact") else 10_001
        for i in range(1, vertices + 1):
            (folder / f"{i:05}.yaml").write_bytes(HEADER + artifact(i))
    elif case.startswith("depth-"):
        vertices = 1
        depth = 50 if case.endswith("exact") else 51
        # The unknown top-level member intentionally isolates the depth diagnostic
        # from structural acceptance. Padding starts at the root mapping.
        (folder / "depth.yaml").write_bytes(HEADER + artifact(1) + b"extra: "
            + b"[" * (depth - 1) + b"x" + b"]" * (depth - 1) + b"\n")
    elif case.startswith(("file-", "total-")):
        total = (100 * MIB - config_file.stat().st_size
                 if case.startswith("total-") else 5 * MIB)
        total += case.endswith("over")
        vertices = (total + 5 * MIB - 1) // (5 * MIB) if case.startswith("total-") else 1
        for i in range(1, vertices + 1):
            prefix = b"---\n" + HEADER + artifact(i) + b"---\n"
            size = min(5 * MIB, total) if case.startswith("total-") else total
            (folder / f"{i:03}.md").write_bytes(prefix + b"x" * (size - len(prefix)))
            total -= size
    else:
        vertices = batches(folder, [artifact(1)])
    paths = sorted([config_file, *folder.iterdir()])
    digest = hashlib.sha256()
    sizes = {}
    observed_edges = 0
    for p in paths:
        raw = p.read_bytes()
        logical = p.relative_to(root).as_posix()
        sizes[logical] = len(raw)
        digest.update(logical.encode() + b"\0" + hashlib.sha256(raw).digest())
        observed_edges += raw.count(b"type: derives_from, target:")
    assert observed_edges == edges
    git_env = dict(os.environ, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z",
                   GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")

    def git(*args):
        return subprocess.check_output(["git", "-c", "maintenance.auto=false", "-c", "gc.auto=0",
                                        "-C", str(root), *args], env=git_env, text=True).strip()

    git("init", "--quiet")
    git("config", "core.autocrlf", "false")
    git("add", "--all")
    git("-c", "user.name=ReqSpindle Tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Resource fixture")
    return {"case": case, "fixture_sha256": digest.hexdigest(), "files": len(sizes) - 1,
            "input_bytes": sum(sizes.values()), "max_file_bytes": max(sizes.values()),
            "config_bytes": sizes["reqspindle.yaml"], "artifacts": vertices, "edges": edges,
            "cyclic_groups": groups, "waivers": int(case == "long-config"),
            "rationale_codepoints": 2_500_000 if case == "long-config" else 0,
            "fixture_git_commit": git("rev-parse", "HEAD")}


def measure(root, output):
    cli = Path(sysconfig.get_path("scripts")) / "reqspindle"
    command = [str(cli), "validate", "--project", str(root), "--format", "json"]
    started = time.monotonic()
    stderr = output.with_suffix(".stderr")
    with output.open("wb") as stream, stderr.open("wb") as errors:
        with subprocess.Popen(command, cwd=output.parent, stdout=stream, stderr=errors) as process:
            _, wait_status, usage = os.wait4(process.pid, 0)
            process.returncode = os.waitstatus_to_exitcode(wait_status)
    wall = time.monotonic() - started
    data = json.loads(output.read_bytes())
    diagnostics = data["diagnostics"]

    def size(value):
        return len(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())

    return {
        "command": command, "wall_seconds": wall,
        "cpu_seconds": usage.ru_utime + usage.ru_stime,
        "peak_child_rss": usage.ru_maxrss,
        "rss_unit": "KiB" if sys.platform.startswith("linux") else "bytes",
        "stdout_bytes": output.stat().st_size, "stderr_bytes": stderr.stat().st_size,
        "max_item_bytes": max(map(size, diagnostics), default=0), "diagnostic_array_bytes": size(diagnostics),
        "exit": process.returncode, "integrity": data["integrity"], "provenance": data["sources"],
        "observed_artifacts": data["summary"]["artifacts"],
        "exported_edges": (sum(len(row["record"].get("relationships", ()))
                               for row in data["graph"]["artifacts"]) if data["graph"] else None),
        "diagnostic_codes": sorted({row["code"] for row in diagnostics}),
        "diagnostic_counts": data["diagnostic_counts"],
    }


def cpu_model():
    proc = Path("/proc/cpuinfo")
    if proc.is_file():
        for line in proc.read_text().splitlines():
            if line.startswith("model name"):
                return line.partition(":")[2].strip()
    return platform.processor()


def check_result(fixture, result):
    case = fixture["case"]
    expected = {
        "cycle": "DECOMPOSITION_CYCLE", "groups": "DECOMPOSITION_CYCLE",
        "file-over": "INPUT_FILE_LIMIT", "total-over": "INPUT_TOTAL_LIMIT",
        "count-over": "INPUT_COUNT_LIMIT", "depth-over": "INPUT_DEPTH_LIMIT",
        "depth-exact": "ARTIFACT_SCHEMA_INVALID",
    }.get(case)
    assert result["exit"] == int(expected is not None)
    if expected:
        assert result["diagnostic_codes"] == [expected]
    else:
        assert result["exported_edges"] == fixture["edges"]
        assert result["observed_artifacts"] == fixture["artifacts"]
        assert result["integrity"] == "valid"
    assert result["provenance"][0]["commit"] == fixture["fixture_git_commit"]
    assert result["stderr_bytes"] == 0
    if case == "groups":
        assert result["diagnostic_counts"] == {"detected": 1001, "exported": 1000, "omitted": 1}
    if case == "count-over":
        assert result["observed_artifacts"] == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case")
    parser.add_argument("work", type=Path)
    parser.add_argument("revision")
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()
    args.work = args.work.resolve()
    args.work.mkdir()
    root = args.work / "project"
    fixture = generate(root, args.case)
    metadata = {
        "revision": args.revision, "generator_revision": args.revision,
        "wheel_sha256": hashlib.sha256(args.wheel.read_bytes()).hexdigest(),
        "platform": platform.platform(), "architecture": platform.machine(),
        "logical_cpu_count": os.cpu_count(),
        "cpu": cpu_model(),
        "physical_ram_bytes": os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE"),
        "python": sys.version, "git": subprocess.check_output(["git", "--version"], text=True).strip(),
        "tool": version("reqspindle"),
        "dependencies": sorted(f'{dist.metadata["Name"]}=={dist.version}' for dist in distributions()),
    }
    for index in range(args.repeat):
        result = measure(root, args.work / "stdout.json")
        print(json.dumps({**metadata, **fixture, **result, "run": index + 1}, sort_keys=True), flush=True)
        check_result(fixture, result)


if __name__ == "__main__":
    main()
