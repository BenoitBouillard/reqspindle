"""Run both proposed decoders with independent literal inputs and expected bytes."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

plan = Path(__file__).resolve().parents[4] / "docs/planning/m3-implementation"
cases = (
    ("normalized-kinds", b'{"a":1E2,"b":-0,"c":-0e0,"d":9007199254740993,"e":"1E2"}',
     b'{"a":100.0,"b":0,"c":-0.0,"d":9007199254740993,"e":"1E2"}\n'),
    ("astral-after-bmp", r'{"\ud83d\ude00":4,"\ue000":1,"e\u0301":null,"\u00e9":[]}'.encode(),
     '{"e\u0301":null,"é":[],"\ue000":1,"😀":4}\n'.encode()),
    ("duplicate-decoded-astral", '{"😀":1,"\\ud83d\\ude00":2}'.encode(), None),
    ("quoted-unpaired-low", br'{"x":"\udc01"}', None),
    ("malformed-utf8-escaped-adjacent", b'"a\xf4\x90\x80\x80\\n"', None),
    ("float-subnormal-and-sign", b'[-3e-324,3e-324,-2e-324,2e-324]',
     b'[-5e-324,5e-324,-0.0,0.0]\n'),
)
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    evidence = root / "evidence"
    evidence.mkdir()
    fixtures = root / "fixtures"
    fixtures.mkdir()
    for name in ("canonical_lexemes.py", "canonical_lexemes.mjs"):
        shutil.copyfile(plan / "evidence" / name, evidence / name)
    rows = []
    for ident, raw, expected in cases:
        digest = hashlib.sha256(expected).hexdigest() if expected is not None else None
        rows.append({"id": ident, "input_hex": raw.hex(),
                     "expected": expected.decode() if expected is not None else None, "sha256": digest})
        print(ident, digest or "reject", flush=True)
    (fixtures / "canonical-lexemes.json").write_text(json.dumps(rows, ensure_ascii=False))
    for interpreter, name in ((sys.executable, "canonical_lexemes.py"), ("node", "canonical_lexemes.mjs")):
        print(interpreter, name, flush=True)
        subprocess.run([interpreter, str(evidence / name)], check=True)
