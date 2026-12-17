"""Build the M3.7 diagnostic-indicator browser fixture (RSP-TST-129, 132, 135 and M3.7 D01 checks).

Usage: python scripts/m37_browser_fixture.py <M3.6 fixture directory from m36_browser_fixture.py>

Adds an `indicators` portal to that directory: the all-types catalogue fixture with an active error, a
warning, an information-only artifact, a waived-only artifact, a mixed waived and active artifact and artifacts
without diagnostics. Also writes `oracle.json`: for each portal, the severity and waiver counts per artifact
computed from `reqspindle validate --format json`, independently of the portal rendering.
"""

import json
from pathlib import Path
import subprocess
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m3_acceptance_fixture import create  # noqa: E402


def run(command, project, *args):
    result = subprocess.run([sys.executable, "-m", "reqspindle", command, "--project", str(project),
                             "--format", "json", *args], capture_output=True)
    assert result.returncode in (0, 1), result.stderr[-2000:]
    return json.loads(result.stdout)


def tally(report):
    counts = {}
    for item in report["diagnostics"]:
        identity = item["artifact_id"]
        if not identity:
            continue
        row = counts.setdefault(identity, {"error": 0, "warning": 0, "info": 0, "waived": 0})
        row["waived" if item.get("outcome") == "waived" else item["severity"]] += 1
    return counts


def main(fixtures):
    work = fixtures / "work" / "indicators"
    create(work, catalogue_pages=True)
    catalogue = work / "artifacts/catalogue.yaml"
    data = yaml.safe_load(catalogue.read_text())
    obsolete = "ALL-RSK-001"
    data["artifacts"] += [
        # Active reference to an obsolete artifact (error by the policy below) and no allocation (information).
        {"id": "ALL-REQ-901", "type": "requirement", "title": "Error and information", "status": "approved",
         "description": "Active diagnostics.", "relationships": [{"type": "mitigates", "target": obsolete}]},
        # The same reference, waived, plus an active no-allocation information diagnostic: mixed.
        {"id": "ALL-REQ-902", "type": "requirement", "title": "Waived and active", "status": "approved",
         "description": "Mixed.", "relationships": [{"type": "mitigates", "target": obsolete}]},
    ]
    catalogue.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    config = work / "reqspindle.yaml"
    text = config.read_text().replace(
        "policies: {WAIVER_UNUSED: {severity: warning}, REQUIREMENT_WITHOUT_ALLOCATION: {severity: info}}",
        "policies: {WAIVER_UNUSED: {severity: warning}, REQUIREMENT_WITHOUT_ALLOCATION: {severity: info},"
        " ACTIVE_ARTIFACT_REFERENCES_OBSOLETE: {severity: error}}")
    text += f"""  - rule: ACTIVE_ARTIFACT_REFERENCES_OBSOLETE
    artifact: ALL-REQ-902
    relationship: {{type: mitigates, target: {obsolete}}}
    rationale: Mixed fixture
"""
    config.write_text(text)
    subprocess.run(["git", "-C", work, "add", "."], check=True)
    subprocess.run(["git", "-C", work, "-c", "user.email=tests@example.invalid", "-c", "user.name=Tests",
                    "commit", "-qm", "Indicators"], check=True)
    build = subprocess.run([sys.executable, "-m", "reqspindle", "build", "--project", str(work), "--output-dir",
                            str(fixtures / "indicators"), "--format", "json"], capture_output=True)
    assert build.returncode in (0, 1), build.stdout[-2000:]
    oracle = {"indicators": tally(run("validate", work)),
              "incomplete": tally(run("validate", fixtures / "work" / "incomplete")),
              "types-2": tally(run("validate", fixtures / "work" / "types"))}
    (fixtures / "oracle.json").write_text(json.dumps(oracle, indent=1, sort_keys=True) + "\n")
    print({name: len(rows) for name, rows in oracle.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
