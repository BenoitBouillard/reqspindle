"""Compare the fixture and self-hosted output with public validation and disk bytes."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

home = Path(sys.argv[1])
command = home / "venv/bin/reqspindle"
for source, portal in (("fixture", "fixture-out"), ("self", "own/portal")):
    project, output = home / source, home / portal
    process = subprocess.run(
        [command, "validate", "--project", project, "--format", "json"],
        check=True, capture_output=True,
    )
    validation = json.loads(process.stdout)
    generation = json.loads((output / "generation.json").read_bytes())["input"]
    for exported, evaluated in (
        ("graph", "graph"), ("diagnostics", "diagnostics"), ("waivers", "waivers"),
        ("settings", "effective_policies"), ("results", "policy_results"),
    ):
        assert generation[exported] == validation[evaluated], (source, exported)
    assert generation["facts"]["provenance"]["sources"] == validation["sources"]
    assert generation["facts"]["validation"]["summary"] == validation["summary"]
    rows = json.loads((output / "manifest.json").read_bytes())["inventory"]
    actual = {file.relative_to(output).as_posix() for file in output.rglob("*") if file.is_file()}
    assert actual == {"manifest.json"} | {row["path"] for row in rows}
    for row in rows:
        content = (output / row["path"]).read_bytes()
        assert (len(content), sha256(content).hexdigest()) == (row["size"], row["sha256"])
    print(source, validation["summary"], len(actual), sum((output / f).stat().st_size for f in actual))
