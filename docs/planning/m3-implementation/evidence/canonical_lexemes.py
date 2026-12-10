"""Planning vectors independently checked using CPython's released encoding."""
import hashlib
import json
import math
from pathlib import Path
import random
import struct
import sys

PATH = Path(__file__).resolve().parents[1] / "fixtures/canonical-lexemes.json"

def pair_hook(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result

def reject_constant(token):
    raise ValueError(token)

def canonical(raw):
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=pair_hook, parse_constant=reject_constant)
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            + "\n").encode("utf-8")

def materialize():
    rows = []
    def add(id_, raw, expected):
        if isinstance(raw, str):
            raw = raw.encode()
        rows.append({"id": id_, "input_hex": raw.hex(), "expected": expected,
                     "sha256": hashlib.sha256(expected.encode()).hexdigest() if expected is not None else None})
    add("astral-and-controls", r' {"😀":"\ud83d\ude00","\uE000":"\r\n\t\b\f\u0001/"}',
        '{"\ue000":"\\r\\n\\t\\b\\f\\u0001/","😀":"😀"}\n')
    add("numeric-kind", '[9007199254740993,9007199254740993.0,1.2300,1E+20,-0,-0E9,-1e-999,0.00001,0.0001]',
        '[9007199254740993,9007199254740992.0,1.23,1e+20,0,-0.0,-0.0,1e-05,0.0001]\n')
    add("null-absence-and-array", '{"z":[],"a":[null,"",{},"é","é"]}', '{"a":[null,"",{},"é","é"],"z":[]}\n')
    add("large-exact-integer", "9"*1500, "9"*1500+"\n")
    for label, raw in {
        "duplicate-unescaped": r'{"a":1,"\u0061":2}', "lone-high": r'"\uD800"', "lone-low": r'"\uDFFF"',
        "invalid-utf8": b'"\xc0\xaf"', "bom": b'\xef\xbb\xbf{}', "leading-zero": '01', "overflow": '1e500',
        "nonfinite": 'NaN', "trailing": '{"a":1} []', "trailing-comma": '[1,]', "literal-control": '"\t"',
    }.items():
        add(label, raw, None)
    rng = random.Random(147)
    for i in range(512):
        value = struct.unpack(">d", rng.getrandbits(64).to_bytes(8, "big"))[0]
        if math.isfinite(value):
            add(f"binary64-{i:03}", format(value, ".20e"), repr(value)+"\n")
    for exponent in range(-1074,1024):
        value=math.ldexp(1.0,exponent)
        add(f"power-{exponent}",format(value,".20e"),repr(value)+"\n")
    PATH.write_text("[\n"+",\n".join("  "+json.dumps(row,ensure_ascii=False) for row in rows)
                    +"\n]\n", encoding="utf-8")

if "--write" in sys.argv:
    materialize()
rows = json.loads(PATH.read_text(encoding="utf-8"))
for row in rows:
    raw = bytes.fromhex(row["input_hex"])
    try:
        actual = canonical(raw)
    except (ValueError, UnicodeError):
        assert row["expected"] is None, row["id"]
    else:
        assert actual == row["expected"].encode(), row["id"]
        assert hashlib.sha256(actual).hexdigest() == row["sha256"], row["id"]
print(f"{len(rows)} canonical lexeme, UTF-8 and rejection observations matched")
