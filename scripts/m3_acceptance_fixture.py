"""Seed the independent browser fixtures for RSP-TST-039/042/043/045/046/057."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

import yaml


def create(root, *, clipped=False):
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
    catalogue.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    config = root / "reqspindle.yaml"
    config.write_text(config.read_text().replace('config_version: "0.1"', 'config_version: "0.2"') + """
waivers:
  - rule: ACTIVE_ARTIFACT_REFERENCES_OBSOLETE
    artifact: ALL-REQ-001
    relationship: {type: mitigates, target: ALL-RSK-001}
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
    create(Path(sys.argv[1]), clipped=sys.argv[2:] == ["--clipped"])
