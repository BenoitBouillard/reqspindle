"""Isolated design probes. No imports from the product."""
import csv
import io
import json
from pathlib import Path
import tempfile
import time
import tracemalloc

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


HERE = Path(__file__).resolve().parent
SCHEMAS = sorted(HERE.glob("schemas/*.json"))
RELEASED = sorted((HERE.parents[2] / "schemas").glob("*.json"))


def schema_probe():
    docs = [json.loads(path.read_text()) for path in SCHEMAS + RELEASED]
    registry = Registry().with_resources((doc["$id"], Resource.from_contents(doc)) for doc in docs)
    for path in SCHEMAS:
        doc = json.loads(path.read_text())
        Draft202012Validator.check_schema(doc)
    for case in json.loads((HERE / "fixtures/contracts.json").read_text()):
        validator = Draft202012Validator({"$ref": case["schema"]}, registry=registry)
        assert validator.is_valid(case["document"]) == case["valid"], case["name"]


def descendant_probe(size, children):
    stamps = [0] * size
    total = 0
    for root in range(size):
        mark = root + 1
        pending = [root]
        stamps[root] = mark
        count = 0
        while pending:
            node = pending.pop()
            for child in children[node]:
                if stamps[child] != mark:
                    stamps[child] = mark
                    count += 1
                    pending.append(child)
        total += count
    return total


def guard(title):
    # Unicode White_Space set is explicit to avoid the language's extra whitespace.
    whitespace = "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
    controls = "".join(chr(i) for i in [*range(32), *range(127, 160)])
    first = title.lstrip(whitespace + controls)[:1]
    add = title[:1] == "'" or title[:1] in set(controls) or first in {"=", "+", "-", "@"}
    return "'" + title if add else title


def export_probe():
    titles = ["=1+1", "'original", "\u2003\x01@value", 'a,"b"\nc', "plain"]
    encoded = io.StringIO(newline="")
    writer = csv.writer(encoded, quoting=csv.QUOTE_ALL, lineterminator="\n")
    writer.writerows([guard(title)] for title in titles)
    decoded = [row[0].removeprefix("'") for row in csv.reader(io.StringIO(encoded.getvalue(), newline=""))]
    assert decoded == titles
    with tempfile.TemporaryFile() as staging:
        for i in range(250_000):
            staging.write(f'"relationship","RSP-REQ-{i+1:03d}","example title"\n'.encode())
        size = staging.tell()
        staging.seek(0)
        delivered = 0
        try:
            while chunk := staging.read(64 * 1024):
                if delivered >= 65536:
                    raise BrokenPipeError("simulated consumer interruption")
                delivered += len(chunk)
        except BrokenPipeError:
            assert delivered == 65536 < size
        else:
            raise AssertionError("fault seam was not reached")
        staging.seek(0)
        assert sum(1 for _ in staging) == 250_000
    return size


if __name__ == "__main__":
    schema_probe()
    print("Schema and fixture checks passed")
    n = 3000
    chain = [tuple(range(i+1, min(i+2, n))) for i in range(n)]
    layered = [tuple(range((i//3+1)*3, min((i//3+2)*3, n))) for i in range(n)]
    for name, edges, expected in [
        ("chain", chain, n*(n-1)//2),
        ("shared layers", layered, n*(n-3)//2),
    ]:
        tracemalloc.start()
        start = time.perf_counter()
        assert descendant_probe(n, edges) == expected
        print(name, expected, round(time.perf_counter()-start, 3), tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    print("staged bytes", export_probe())
