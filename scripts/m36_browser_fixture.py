"""Build the M3.6 browser smoke portals (RSP-TST-124, 129, 135, 137, 327, 333).

Usage: python scripts/m36_browser_fixture.py <empty output directory>

Writes four portals with the installed `reqspindle`:
- types-1, types-2: the all-types acceptance fixture, then a regenerated build after one more commit;
- documents: documents with leading, non-leading, repeated, numbered, mixed and absent headings,
  tables, a title led by a wide authorized image and an exceptionally long valid identifier (G3 F-02, F-03);
- incomplete: a valid graph whose diagnostic selection is clipped (more than 1,000 diagnostics).
"""

import json
from pathlib import Path
import struct
import zlib
import shutil
import subprocess
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m3_acceptance_fixture import create  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TABLE = """# Tables and identifiers

## Representative table

| ID | Done | Count | Status | Description |
| --- | :-: | --: | --- | --- |
| DEC-001 | ✓ | 3 | approved | Short identifiers such as APS-UC-026 and RSP-REQ-354 stay whole in ordinary prose that wraps normally. |
| [RSP-REQ-354](#representative-table) | ✗ | 12 | in_review | Long https://example.com/a/very/long/path/that/never/ends?with=query&and=more value and a hash 0123456789abcdef0123456789abcdef0123456789abcdef. |
| `RSP-TST-137` | ✓ | 0 | draft | Inline `a-very-long-inline-code-token-value` and **bold** text; <b>hostile-markup</b>. |

## Many narrow columns

| C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | C11 | C12 | C13 | C14 |
| -- | -- | -- | -- | -- | -- | -- | -- | -- | --- | --- | --- | --- | --- |
| A-1 | B-2 | C-3 | D-4 | E-5 | F-6 | G-7 | H-8 | I-9 | J-10 | K-11 | L-12 | M-13 | N-14 |

```mermaid
flowchart LR
  A[DEC-001] --> B[RSP-REQ-354]
```
"""
DOCUMENTS = {
    "title.md": "# The [Guide](many.md) *Title*\n\n## Intro\n\nText.\n\n### Deep\n\n## Intro\n",
    "intro.md": "Preface before the first heading.\n\n# Heading After\n\n## Sub\n",
    "many.md": "# One\n\n# 1. Two\n\n## 2.1 Sub\n\n# One\n",
    "plain.md": "Plain notes without headings.\n",
    "tables.md": TABLE,
    "mixed.md": "# Alpha\n\n## Beta\n\n# Gamma\n\n### Delta\n",
    "banner.md": "# ![Wide banner](wide.png) Banner title\n\nText under a wide title image.\n",
}
# A valid identifier far longer than a narrow line (requirement numbers have no upper bound).
LONG_ID = "DEMO-REQ-1" + "0" * 120


def png(width, height):
    """A small valid single-colour PNG of the given size."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\x00" + b"\x40\x80\xc0" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def commit(root, message):
    git(root, "add", "--all")
    git(root, "-c", "user.email=tests@example.invalid", "-c", "user.name=Tests", "commit", "-qm", message)


def build(project, output):
    result = subprocess.run([sys.executable, "-m", "reqspindle", "build", "--project", str(project),
                             "--output-dir", str(output), "--format", "json"], capture_output=True, check=False)
    data = json.loads(result.stdout)
    assert result.returncode == 0 and data["status"] == "success", result.stdout[-2000:]
    return data


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not any(out.iterdir()), "output directory must be empty"
    work = out / "work"
    results = {}

    types = work / "types"
    create(types)
    results["types-1"] = build(types, out / "types-1")
    catalogue = types / "artifacts/catalogue.yaml"
    data = yaml.safe_load(catalogue.read_text())
    data["artifacts"][0]["description"] += " Regenerated."
    catalogue.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    commit(types, "Regenerate")
    results["types-2"] = build(types, out / "types-2")

    documents = work / "documents"
    shutil.copytree(ROOT / "examples" / "minimal", documents)
    git(documents, "init", "-q")
    config = documents / "reqspindle.yaml"
    config.write_text(config.read_text().replace('"0.1"', '"0.3"')
                      + 'portal:\n  resources:\n    include: ["docs/wide.png"]\n')
    (documents / "artifacts/health-check.md").unlink()
    records = [
        {"id": "DEMO-UC-001", "type": "use_case", "title": "Check the service", "status": "draft",
         "description": "An operator checks the service.",
         "documents": [f"../docs/{name}" for name in DOCUMENTS] + ["../docs/title.md#intro-1"],
         "body": TABLE.split("\n", 2)[2]},
        {"id": "DEMO-REQ-001", "type": "requirement", "title": "Respond", "status": "approved",
         "description": "The service shall respond.",
         "relationships": [{"type": "addresses", "target": "DEMO-UC-001"}]},
        {"id": LONG_ID, "type": "requirement", "title": "Exceptionally long identifier", "status": "draft",
         "description": "Wraps only when longer than the line.",
         "relationships": [{"type": "addresses", "target": "DEMO-UC-001"}]},
    ]
    (documents / "artifacts/use-cases.yaml").write_text(yaml.safe_dump({"schema_version": "0.3", "artifacts": records}))
    (documents / "docs").mkdir()
    for name, text in DOCUMENTS.items():
        (documents / "docs" / name).write_text(text, encoding="utf-8")
    (documents / "docs/wide.png").write_bytes(png(2400, 160))
    commit(documents, "Documents")
    results["documents"] = build(documents, out / "documents")

    incomplete = work / "incomplete"
    shutil.copytree(ROOT / "examples" / "all-types", incomplete)
    git(incomplete, "init", "-q")
    catalogue = incomplete / "artifacts/catalogue.yaml"
    data = yaml.safe_load(catalogue.read_text())
    data["artifacts"].extend({"id": f"ALL-REQ-{number}", "type": "requirement", "title": f"Unallocated {number}",
                              "status": "approved", "description": "Clipping fixture."}
                             for number in range(1001, 2003))
    catalogue.write_text(yaml.safe_dump(data, sort_keys=False))
    config = incomplete / "reqspindle.yaml"
    config.write_text(config.read_text().replace('config_version: "0.1"', 'config_version: "0.2"')
                      + "\npolicies: {REQUIREMENT_WITHOUT_ALLOCATION: {severity: warning}}\n")
    commit(incomplete, "Incomplete diagnostics")
    results["incomplete"] = build(incomplete, out / "incomplete")
    assert results["incomplete"]["validation"]["diagnostics_complete"] is False, results["incomplete"]["validation"]

    summary = {name: {"generation": data["generation"]["content_fingerprint"],
                      "diagnostics_complete": data["validation"]["diagnostics_complete"]}
               for name, data in results.items()}
    (out / "fixtures.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
