"""Collect version-, wheel- and oracle-bound readback for CT-06 and DET-02."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

from reqspindle.portal.canonical import canonical_json, freeze, read_json
from reqspindle.portal import canonical
from reqspindle.report import render_json

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs" / "planning" / "m3-implementation"
FIXTURES = PLAN / "fixtures"
RECEIPTS = ("CT-06", "DET-02")


def digest(raw):
    return sha256(raw).hexdigest()


def command(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True).strip()


def readback(lexemes, vectors):
    actual = []
    for row in lexemes:
        try:
            actual.append(digest(canonical_json(read_json(bytes.fromhex(row["input_hex"])))))
        except (ValueError, UnicodeError):
            actual.append(None)
    domains = {
        row["name"]: digest(row["raw_utf8"].encode() if "raw_utf8" in row
                            else canonical_json(freeze(row["value"])))
        for row in vectors
    }
    order = [digest(canonical_json(read_json(raw))) for raw in (b'{"a":1,"z":0}', b'{"z":0,"a":1}')]
    return {"lexemes": actual, "vectors": domains, "order": order}


def checks(readbacks, expected):
    literal = all(result["lexemes"] == expected["lexemes"] and result["vectors"] == expected["vectors"]
                  for result in readbacks)
    order = all(result["order"][0] == result["order"][1] for result in readbacks)
    pairs = (
        ("json-null", "json-absent"), ("ordered-forward", "ordered-reverse"),
        ("decomposed", "composed"), ("number-string", "number-int"),
    )
    material = [all(result["vectors"][left] != result["vectors"][right] for result in readbacks)
                for left, right in pairs]
    return {
        "CT-06.main.all-literal-digests-equal-1439d3ae1d":
            "all literal digests equal" if literal else "literal digest mismatch",
        "CT-06.main.object-reorder-equal-9a52fc4375":
            "object reorder equal" if order else "object reorder changed canonical bytes",
        "CT-06.main.null-absent-array-reversal-and-unicode-disti-830b9450be":
            "null/absent, array reversal and Unicode distinctions remain unequal"
            if all(material[:3]) else "a material distinction was lost",
        "DET-02.main.only-order-variants-identical-0a0aa53a9d":
            "only order variants identical" if order and all(material) else "equality mismatch",
        "DET-02.main.four-material-differences-unequal-18ba4aa8f0":
            "four material differences unequal" if all(material) else "a material distinction was lost",
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    receipt_contract = PLAN / "evidence"
    sys.path.insert(0, str(receipt_contract))
    from receipt_binding import gate

    commit = command("git", "rev-parse", "HEAD")
    tree = command("git", "rev-parse", "HEAD^{tree}")
    if command("git", "status", "--porcelain"):
        parser.error("Evidence requires a clean source checkout")
    if command("node", "--version") != "v24.22.3" or platform.python_version() != "3.12.14":
        parser.error("Canonical evidence requires the pinned reference Python and Node versions")
    with zipfile.ZipFile(args.wheel) as archive:
        if archive.read("reqspindle/portal/canonical.py") != Path(canonical.__file__).read_bytes():
            parser.error("Installed canonical reader differs from the wheel")
        for entry in ("reqspindle/portal/canonical.py", "reqspindle/report.py"):
            if archive.read(entry) != (ROOT / "src" / entry).read_bytes():
                parser.error("Wheel differs from the current source checkout")

    lexemes_path = FIXTURES / "canonical-lexemes.json"
    vectors_path = FIXTURES / "canonical-vectors.json"
    lexemes = json.loads(lexemes_path.read_bytes())
    vectors = json.loads(vectors_path.read_bytes())
    expected = {"lexemes": [row["sha256"] for row in lexemes],
                "vectors": {row["name"]: row["expected_sha256"] for row in vectors}}
    python = readback(lexemes, vectors)
    node = json.loads(command("node", "frontend/test/canonical-readback.mjs",
                              str(lexemes_path), str(vectors_path)))
    typed_results = checks((python, node), expected)
    registry = json.loads((PLAN / "observation-registry.json").read_bytes())
    fixtures = {path.name: digest(path.read_bytes()) for path in (lexemes_path, vectors_path)}
    environment = {
        "axis": "canonical_vectors", "os": platform.platform(),
        "python": platform.python_version(), "node": command("node", "--version"),
        "package": importlib.metadata.version("reqspindle"),
        "method": "installed Python reader and exact-source Node reader, using both approved golden inputs",
    }
    binding = {
        "candidate_commit": commit, "candidate_tree": tree, "wheel_sha256": digest(args.wheel.read_bytes()),
        "fixture_sha256": digest(render_json(fixtures)), "environment_sha256": digest(render_json(environment)),
    }
    obligations = {}
    evidence_bytes = {}
    receipts = []
    actual_dir = output / "actual"
    actual_dir.mkdir(exist_ok=True)
    for criterion in RECEIPTS:
        for observation in registry[criterion]["observations"]:
            identity = observation["id"]
            oracle = observation["expected"]
            actual = typed_results[identity]
            obligations[identity] = {"expected": oracle, "binding": binding}
            encoded = render_json(actual)
            actual_sha = digest(encoded)
            evidence_bytes[actual_sha] = encoded
            (actual_dir / f"{actual_sha}.json").write_bytes(encoded)
            receipts.append({
                "id": identity, "binding": binding, "oracle_sha256": digest(render_json(oracle)),
                "expected": oracle, "actual": actual, "actual_sha256": actual_sha,
                "status": "PASS" if actual == oracle else "FAIL",
            })
    passed, dispositions = gate(obligations, receipts, evidence_bytes)
    totals = Counter(dispositions.values())
    totals["NOT_RUN"] = sum(len(group["observations"]) for group in registry.values()) - len(dispositions)
    for name, value in {
        "environment": environment, "fixtures": fixtures, "python-readback": python, "node-readback": node,
        "receipts": receipts, "dispositions": dispositions, "totals": dict(totals),
    }.items():
        (output / f"{name}.json").write_bytes(render_json(value))
    print(json.dumps(dict(totals), sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
