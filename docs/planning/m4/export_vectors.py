"""Validate the probe output against independently authored golden bytes."""
import csv
from contextlib import contextmanager
import io
import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from capacity import deliver_projection, json_requirement, output, project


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


def staged_completeness():
    refused = substituted = accepted = 0
    with TemporaryDirectory() as root:
        observed = []
        @contextmanager
        def factory():
            with NamedTemporaryFile(dir=root) as spool:
                yield spool
                observed.append(spool.tell())

        def attempt(meta, rows, expected, fmt, *, golden=None):
            stdout, stderr = io.BytesIO(), io.BytesIO()
            status=deliver_projection(meta,rows,expected,fmt,stdout,stderr,factory)
            assert not list(Path(root).iterdir()), "private spool survived delivery"
            if golden is None:
                assert status==2 and stdout.getvalue()==b""
                assert stderr.getvalue()==b"Traceability output could not be delivered.\n"
            else:
                assert status==0 and stdout.getvalue()==golden and stderr.getvalue()==b""

        for mode in ("test","allocation"):
            meta, authority=project(mode,1,2,1)
            def missing_last():
                row=next(authority())
                yield dict(row,targets=row["targets"][:-1])
            def changed_last():
                row=next(authority())
                first,last=row["targets"]
                yield dict(row,targets=[first,dict(last,id=last["id"][:-3]+"003")])
            for fmt in ("json","csv"):
                attempt(meta,missing_last,authority,fmt)
                refused += 1
                attempt(meta,changed_last,authority,fmt)
                substituted += 1
        for _,(document,goldens) in vectors().items():
            meta={k:v for k,v in document.items() if k!="requirements"}
            # The committed fixture is the authorized projection. Exercise the
            # renderer through a separate read, including hidden-only and mixed rows.
            def expected():
                return iter(document["requirements"])
            def actual():
                return iter(json.loads(goldens["json"])["requirements"])
            for fmt,golden in goldens.items():
                attempt(meta,actual,expected,fmt,golden=golden)
                accepted += 1
        assert len(observed)==accepted
    print(f"{refused} omitted and {substituted} substituted last-target deliveries refused with empty stdout and spool cleanup; {accepted} matched deliveries")


if __name__=="__main__":
    vectors()
    lazy_target_check()
    staged_completeness()
    print("Eight export goldens matched, with all CSV columns and metadata checked")
