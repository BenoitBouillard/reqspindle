"""Measure realistic envelope parsing separately from a bounded Git read stream."""
import hashlib
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

from reqspindle.configuration import configuration
from reqspindle.filesystem import open_directory
from reqspindle.parsing import parse
from reqspindle.schema import SCHEMAS, validator

from pack_slice import ENV, GIT, git


def dense(base, files, records):
    now = time.perf_counter
    repo = base/"source"
    repo.mkdir()
    git(repo, "init", "-q", setup=True)
    (repo/"reqspindle.yaml").write_text(
        "config_version: '0.1'\nproject: Dense\nsources:\n"
        "  - key: project\n    path: .\n    namespaces: [DENSE]\n"
        "    include: [docs/requirements/*.yaml, docs/requirements/*.md]\n"
    )
    docs = repo/"docs/requirements"
    docs.mkdir(parents=True)
    with open_directory(repo) as root:
        assert len(configuration(root).includes) == 2

    expected = raw_bytes = 0
    for i in range(files):
        markdown = i % 4 == 0
        count = 1 if markdown else records
        envelope = ["schema_version: '0.1'", "artifacts:"]
        for j in range(count):
            expected += 1
            envelope += [
                f"  - id: DENSE-REQ-{expected:03d}", "    type: requirement",
                f"    title: 'Telemetry sample {i}/{j}'", "    status: draft",
                "    description: 'Report the available measurement and its recorded operating mode.'",
                "    tags: [telemetry, incremental-adoption]",
            ]
        text = "\n".join(envelope) + "\n"
        if markdown:
            text = "---\n" + text + "---\n\nDocument recorded units and missing values.\n"
        body = text.encode("utf-8")
        raw_bytes += len(body)
        (docs/f"bundle-{i:04d}.{'md' if markdown else 'yaml'}").write_bytes(body)

    git(repo, "add", ".", setup=True)
    git(repo, "-c", "user.name=Probe", "-c", "user.email=probe@example.invalid",
        "commit", "-qm", "dense fixture", setup=True)
    git(repo, "repack", "-adq", setup=True)
    # This direct access is a fixture measurement control; pack_slice separately
    # measures the proposed isolation seam.
    entries = git(repo, "ls-tree", "-r", "-z", "HEAD:docs/requirements").split(b"\0")[:-1]
    queries = []
    for line in entries:
        meta, name = line.split(b"\t")
        queries.append((meta.split()[-1], name))
    script = f'cd "$1" && exec /usr/bin/env -i PATH="$2" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL= GIT_NO_REPLACE_OBJECTS=1 "{GIT}" cat-file --batch'
    started = now()
    digest = hashlib.sha256()
    observed = consumed = 0
    check = validator(SCHEMAS["artifacts"])
    with tempfile.TemporaryFile() as queue:
        queue.write(b"".join(oid+b"\n" for oid, _ in queries))
        queue.seek(0)
        child = subprocess.Popen(
            ["/bin/sh", "-c", script, "dense", str(repo), ENV["PATH"]],
            stdin=queue, stdout=subprocess.PIPE,
        )
        for (oid, name) in queries:
            out_oid, kind, size = child.stdout.readline(128).split()
            assert (out_oid, kind) == (oid, b"blob")
            size = int(size)
            assert size <= 5 << 20
            body = child.stdout.read(size)
            assert len(body) == size and child.stdout.read(1) == b"\n"
            consumed += size
            digest.update(body)
            parsed = parse(body, markdown=name.endswith(b".md"))
            if observed == 0 or observed > expected-2*records:
                check.validate(parsed)
            observed += len(parsed["artifacts"])
        assert child.stdout.read(1) == b""
        _, status, usage = os.wait4(child.pid, 0)
        child.returncode = os.waitstatus_to_exitcode(status)
        assert not child.returncode
        child.stdout.close()
    assert observed == expected and consumed == raw_bytes
    print("files", files, "records", expected, "bytes", consumed,
          "seconds", round(now()-started, 4), "parent_peak_kib", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
          "git_peak_kib", usage.ru_maxrss, "git_user_seconds", round(usage.ru_utime, 4),
          "fixture_payload_sha256", digest.hexdigest())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-dense-") as directory:
        dense(Path(directory), int(sys.argv[1]), int(sys.argv[2]))
