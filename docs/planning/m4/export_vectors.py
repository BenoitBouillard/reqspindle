"""Validate the probe output against independently authored golden bytes."""
import csv
import io
import json
from pathlib import Path

from capacity import json_requirement, output


def vectors():
    root=Path(__file__).resolve().parent/"fixtures/export"
    result={}
    for path in sorted(root.glob("*.json")):
        document=json.loads(path.read_bytes())
        meta={k:v for k,v in document.items() if k!="requirements"}
        matched={}
        for fmt in ("json","csv"):
            expected=path.with_suffix("."+fmt).read_bytes()
            actual=b"".join(output(meta,lambda:iter(document["requirements"]),fmt))
            assert actual==expected,(path.stem,fmt)
            if fmt=="csv":
                # Compare all 19 columns, including blanks and both metadata records.
                cells=lambda b:list(csv.reader(io.StringIO(b.decode("utf-8"),newline="")))
                assert cells(actual)==cells(expected)
                assert all(len(row)==19 for row in cells(actual))
            matched[fmt]=expected
        result[path.stem]=(document,matched)
    assert len(result)==4
    return result

def lazy_target_check():
    consumed=[]
    count=1_000
    def targets():
        for identity in sorted(f"DEMO-TST-{i+1:03d}" for i in range(count)):
            consumed.append(identity)
            yield dict(id=identity,title="one target")
    chunks=json_requirement(dict(id="DEMO-REQ-001",target_count=count,targets=targets()))
    head=b""
    while not head.endswith(b'"targets":['):
        head+=next(chunks)
    assert not consumed
    first=next(chunks)
    assert len(consumed)==1 and b"DEMO-TST-001" in first
    decoded=json.loads(head+first+b"".join(chunks))
    assert len(decoded["targets"])==count and decoded["targets"][-1]["id"]=="DEMO-TST-999"


if __name__=="__main__":
    vectors()
    lazy_target_check()
    print("Eight export goldens matched, with all CSV columns and metadata checked")
