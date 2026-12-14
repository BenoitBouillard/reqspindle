"""Measure installed traceability producers before parsing their output."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import time

import yaml

from m2_resources import artifact, batches, config, generate
from reqspindle.traceability import CSV_HEADER


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def large_export(root):
    root.mkdir()
    folder = root / "artifacts"
    folder.mkdir()
    (root / ".gitignore").write_text("build/\n")
    (root / "reqspindle.yaml").write_text('''config_version: "0.3"
project: Matrix resources
sources:
  - {key: scale, path: ., namespaces: [X], include: ["artifacts/*.yaml", "artifacts/*.md"]}
portal:
  source_links:
    file_url: "https://example.invalid/{revision}/{path}"
''')
    bases = {"status": "approved", "description": "Traceability resource fixture"}
    requirement_ids = [f"X-REQ-{number:03d}" for number in range(1, 101)]
    titles = ["=1+1", "+12", "-1", "@value", "\t=9", "'authored",
              "\u2003\x01@value", 'a,"quoted"\nline two', "Ω 𝄞", "0012", "\x85abc"]
    requirements = [dict(bases, type="requirement", id=identity,
                         title=titles[index] if index < len(titles) else "Requirement")
                    for index, identity in enumerate(requirement_ids)]
    tests = [dict(bases, type="test_case", id=f"X-TST-{number:03d}",
                  title="Target " + ("α" * 2500) + f" {number:03d}",
                  method="manual" if number % 2 else "automated", level="unit",
                  relationships=[{"type": "verifies", "target": identity}
                                 for identity in requirement_ids],
                  steps=["Observe"], expected=["Observed"])
             for number in range(1, 52)]
    tests[0]["implementation_refs"] = [{"path": "missing/a b#é.py", "selector": "<case>[one]"}]
    (folder / "requirements.yaml").write_text(yaml.safe_dump({"schema_version": "0.1",
                                                            "artifacts": requirements}, allow_unicode=True))
    (folder / "tests.yaml").write_text(yaml.safe_dump({"schema_version": "0.2",
                                                     "artifacts": tests}, allow_unicode=True))
    (folder / "guide.md").write_text('''---
schema_version: "0.2"
artifacts:
  - {id: X-ACT-001, type: actor, title: User, status: draft, description: Persona}
---
A nonempty project Markdown record.
''')
    git(root, "init", "-q")
    git(root, "add", "--all")
    git(root, "-c", "user.name=ReqSpindle Tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Export resource fixture")
    return {"case": "large-export", "artifacts": 152, "edges": 5100,
            "fixture_git_commit": git(root, "rev-parse", "HEAD"),
            "input_bytes": sum(file.stat().st_size for file in [root / "reqspindle.yaml", *folder.iterdir()])}


def dense_medium(root):
    root.mkdir()
    folder = root / "artifacts"
    folder.mkdir()
    config_file = config(root)
    count = 500
    batches(folder, (artifact(identity, range(1, identity)) for identity in range(1, count + 1)))
    git(root, "init", "-q")
    git(root, "add", "--all")
    git(root, "-c", "user.name=ReqSpindle Tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Dense acyclic fixture")
    return {"case": "dense-medium", "artifacts": count, "edges": count * (count - 1) // 2,
            "fixture_git_commit": git(root, "rev-parse", "HEAD"),
            "input_bytes": sum(file.stat().st_size for file in [config_file, *folder.iterdir()])}


def measured(command, output):
    started = time.monotonic()
    stderr = output.with_suffix(output.suffix + ".stderr")
    with output.open("wb") as stream, stderr.open("wb") as errors:
        with subprocess.Popen(command, stdout=stream, stderr=errors) as process:
            producer_hwm = 0
            status_file = Path(f"/proc/{process.pid}/status")
            while True:
                try:
                    information = status_file.read_text()
                    for line in information.splitlines():
                        if line.startswith("VmHWM:"):
                            producer_hwm = max(producer_hwm, int(line.split()[1]))
                            break
                except FileNotFoundError:
                    pass
                reaped, status, usage = os.wait4(process.pid, os.WNOHANG)
                if reaped:
                    process.returncode = os.waitstatus_to_exitcode(status)
                    break
                time.sleep(0.02)
    elapsed = time.monotonic() - started
    with output.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"seconds": round(elapsed, 3), "producer_sampled_hwm_kib": producer_hwm,
            "wait4_max_rss_kib": usage.ru_maxrss,
            "exit": process.returncode, "stderr_bytes": stderr.stat().st_size,
            "output_bytes": output.stat().st_size, "sha256": digest}


def datasets(fixture, root, work):
    cli = str(Path(sysconfig.get_path("scripts")) / "reqspindle")
    command = [cli, "traceability", "--project", str(root)]
    for fmt in ("json", "csv"):
        output = work / f"matrix.{fmt}"
        result = measured([*command, "--format", fmt], output)
        print(json.dumps({**fixture, **result, "format": fmt}, sort_keys=True), flush=True)
        assert result["exit"] == 0 and result["stderr_bytes"] == 0

    data = json.loads((work / "matrix.json").read_bytes())
    rows = data["requirements"]
    wide = fixture["case"] == "large-export"
    count = 100 if wide else fixture["artifacts"]
    assert len(rows) == count
    assert [row["id"] for row in rows] == sorted(f"X-REQ-{i:03d}" for i in range(1, count + 1))
    for row in rows:
        number = int(row["id"].rsplit("-", 1)[1])
        descendants = row["descendant_coverage"]
        if fixture["case"] in {"dense", "dense-medium"}:
            # The last vertex omits 776 authored links but reaches their targets
            # through the other vertices of the complete DAG.
            expected = count - number
        elif fixture["case"] == "deep":
            expected = count - number
        else:
            expected = 0
        assert descendants["assessed"] == expected and descendants["covered"] == 0
        if wide:
            assert row["direct_covered"] and row["target_count"] == 51
            assert [value["id"] for value in row["targets"]] == [f"X-TST-{i:03d}" for i in range(1, 52)]
        else:
            assert not row["direct_covered"] and row["target_count"] == 0 and row["targets"] == []

    with (work / "matrix.csv").open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        assert next(reader) == list(CSV_HEADER)
        metadata = next(reader)
        assert metadata[0] == "metadata"
        assert json.loads(metadata[1]) == {key: value for key, value in data.items() if key != "requirements"}
        for row in rows:
            expected = row["targets"] or [None]
            for target in expected:
                cells = next(reader)
                assert len(cells) == 19 and cells[2] == row["id"]
                assert cells[3].removeprefix("'") == row["title"]
                assert cells[10] == str(row["target_count"])
                assert cells[12] == (target["id"] if target else "")
                if target:
                    assert cells[13] == target["title"]
        assert next(reader, None) is None
    if wide:
        pipe = subprocess.Popen([*command, "--format", "json"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        with pipe:
            prefix = pipe.stdout.read(137)
            pipe.stdout.close()
            diagnostic = pipe.stderr.read()
        assert pipe.returncode == 2 and len(prefix) == 137
        assert diagnostic == b"Traceability output could not be delivered.\n"
        with (work / "matrix.json").open("rb") as wire:
            assert wire.read(137) == prefix
        print(json.dumps({"case": "real-consumer-interruption", "prefix_bytes": len(prefix),
                          "exit": pipe.returncode, "stderr": diagnostic.decode().strip()}), flush=True)
        bounded_spool(root, work)


def bounded_spool(root, work):
    child = r"""
from contextlib import contextmanager
import errno
from pathlib import Path
import resource
import signal
import sys
from tempfile import NamedTemporaryFile

from reqspindle.cli import main
from reqspindle import traceability

fault = sys.argv[3]
marker = Path(sys.argv[2]).parent / f"{fault}.errno"

@contextmanager
def finite(*, dir):
    if fault == "file-size":
        signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
        resource.setrlimit(resource.RLIMIT_FSIZE, (32768, 32768))
    with NamedTemporaryFile(dir=sys.argv[2]) as output:
        class Spool:
            def write(self, data):
                try:
                    if fault == "device-full" and output.tell() + len(data) > 32768:
                        with open("/dev/full", "wb", buffering=0) as exhausted:
                            return exhausted.write(data)
                    return output.write(data)
                except OSError as exc:
                    expected = errno.ENOSPC if fault == "device-full" else errno.EFBIG
                    if exc.errno == expected:
                        marker.write_text(str(exc.errno))
                    raise

            def flush(self):
                return output.flush()
        yield Spool()

traceability.TemporaryFile = finite
raise SystemExit(main(["traceability", "--project", sys.argv[1], "--format", "json"]))
"""
    spool_dir = work / "spool"
    spool_dir.mkdir()
    for fault in ("file-size", "device-full"):
        proc = subprocess.run([sys.executable, "-c", child, str(root), str(spool_dir), fault],
                              capture_output=True)
        assert proc.returncode == 2 and proc.stdout == b"" and list(spool_dir.iterdir()) == []
        assert proc.stderr == b"Traceability output could not be delivered.\n"
        marker = work / f"{fault}.errno"
        assert marker.is_file()
        print(json.dumps({"case": fault, "limit_bytes": 32768, "exit": 2,
                          "errno": int(marker.read_text()), "stdout_bytes": 0,
                          "private_spool_remaining": 0}), flush=True)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("case", choices=["deep", "dense", "dense-medium", "total-exact", "large-export"])
    args = parser.parse_args()
    args.work.mkdir()
    root = args.work / "project"
    match args.case:
        case "large-export":
            fixture = large_export(root)
        case "dense-medium":
            fixture = dense_medium(root)
        case _:
            fixture = generate(root, args.case)
    datasets(fixture, root, args.work)


if __name__ == "__main__":
    main()
