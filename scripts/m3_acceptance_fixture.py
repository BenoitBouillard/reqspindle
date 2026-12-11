"""Seed the independent browser fixtures for RSP-TST-039/042/043/045/046/057/129–132/143–146."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

import yaml


def create(root, *, clipped=False, catalogue_pages=False):
    shutil.copytree(Path(__file__).resolve().parents[1] / "examples" / "all-types", root)
    catalogue = root / "artifacts/catalogue.yaml"
    data = yaml.safe_load(catalogue.read_text())
    for number, title, description, tags, parents in [
        (3, "Straße token", "orangedesc", ["facet-gold", "alphatag"], [1]),
        (4, "Rival", "strasse token", ["facet-blue"], [2, 3]),
    ]:
        data["artifacts"].append({
            "id": f"ALL-REQ-{number:03}", "type": "requirement", "title": title, "status": "draft",
            "description": description, "tags": tags,
            "relationships": [{"type": "derives_from", "target": f"ALL-REQ-{parent:03}"} for parent in parents],
        })
    data["artifacts"][-2]["body"] = (
        "bodymark\n\n![Remote pixel](https://example.invalid/canary.png)\n\n"
        "<script>literal payload</script>\n\nAuthor value /fixture-path and secret-shaped SAMPLE-NOT-A-KEY.\n"
    )
    if catalogue_pages:
        root_requirement = next(row for row in data["artifacts"] if row["id"] == "ALL-REQ-001")
        root_requirement["relationships"].append({"type": "allocated_to", "target": "ALL-CMP-002"})
        data["artifacts"].append({"id": "ALL-CMP-002", "type": "component", "title": "Second component",
                                  "status": "draft", "description": "Another allocated component."})
        for number in range(101, 225):
            data["artifacts"].append({
                "id": f"ALL-REQ-{number:03}", "type": "requirement", "status": "draft",
                "title": "Catalogue alpha" if number == 224 else "Catalogue tied",
                "description": "Multi-page catalogue fixture.", "tags": ["i3-page"],
            })
        data["artifacts"].append({
            "id": "ALL-REL-002", "type": "release", "title": "Development checkout", "status": "draft",
            "description": "A build from the current checkout.",
            "kind": "development", "sources": [{"key": "all-types", "revision_policy": "checkout"}],
        })
    catalogue.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    config = root / "reqspindle.yaml"
    policy_settings = "policies: {WAIVER_UNUSED: {severity: warning}}"
    if catalogue_pages:
        policy_settings = ("policies: {WAIVER_UNUSED: {severity: warning}, "
                           "REQUIREMENT_WITHOUT_ALLOCATION: {severity: info}}")
    config.write_text(config.read_text().replace('config_version: "0.1"', 'config_version: "0.2"') + f"""
{policy_settings}
waivers:
  - rule: ACTIVE_ARTIFACT_REFERENCES_OBSOLETE
    artifact: ALL-REQ-001
    relationship: {{type: mitigates, target: ALL-RSK-001}}
    rationale: Browser acceptance fixture
  - rule: REQUIREMENT_WITHOUT_ALLOCATION
    artifact: ALL-REQ-002
    rationale: Unused waiver fixture
""")
    subprocess.run(["git", "init", "-q", root], check=True)
    subprocess.run(["git", "-C", root, "config", "maintenance.auto", "false"], check=True)
    subprocess.run(["git", "-C", root, "config", "gc.auto", "0"], check=True)
    subprocess.run(["git", "-C", root, "add", "."], check=True)
    subprocess.run(["git", "-C", root, "-c", "user.email=tests@example.invalid",
                    "-c", "user.name=Tests", "commit", "-qm", "Independent fixture"], check=True)
    if clipped:
        records = [{"type": "unrecognized", "title": f"Invalid {i}"} for i in range(1004)]
        (root / "artifacts/clipped.yaml").write_text(json.dumps({"schema_version": "0.1", "artifacts": records}))


if __name__ == "__main__":
    create(Path(sys.argv[1]), clipped="--clipped" in sys.argv[2:],
           catalogue_pages="--catalogue-pages" in sys.argv[2:])
