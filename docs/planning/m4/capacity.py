"""Isolated descendant, complete export, and stream delivery probes."""
import csv
from hashlib import sha256
import io
from itertools import zip_longest
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

from oracles import canonical, ratio
from probe import guard

HEADER = ("record_kind metadata requirement_id requirement_title requirement_status assessed direct_covered "
          "descendant_covered descendant_assessed descendant_percent target_count target_visibility target_id "
          "target_title target_type target_status target_method target_level target_eligible").split()


def counts(edges, approved, covered):
    totals = []
    stamp = [0] * len(edges)
    for root in range(len(edges)):
        pending = [root]
        stamp[root] = root + 1
        assessed = hits = 0
        while pending:
            for child in edges[pending.pop()]:
                if stamp[child] != root + 1:
                    stamp[child] = root + 1
                    pending.append(child)
                    assessed += approved[child]
                    hits += covered[child]
        totals.append((assessed, hits))
    return totals


def union_counts(edges, approved, covered, batch=256):
    totals = [[0, 0] for _ in edges]
    for first in range(0,len(edges),batch):
        assessment = verification = 0
        limit = min(first+batch,len(edges))
        for i in range(first,limit):
            assessment |= approved[i] << (i-first)
            verification |= covered[i] << (i-first)
        masks = [0] * len(edges)
        for i in reversed(range(len(edges))):
            mask = 0
            for child in edges[i]:
                mask |= masks[child]
            totals[i][0] += (mask & assessment).bit_count()
            totals[i][1] += (mask & verification).bit_count()
            masks[i] = mask | (1 << (i-first) if first <= i < limit else 0)
    return list(map(tuple,totals))


def workload(kind):
    n = {"chain":10000,"tree":10000,"layered":6000,"diamond":4000,"dense":1000}[kind]
    if kind=="chain":
        edges=[range(i+1,min(n,i+2)) for i in range(n)]
        oracle=lambda i: range(i+1,n)
    elif kind=="layered":
        edges=[range((i//3+1)*3,min(n,(i//3+2)*3)) for i in range(n)]
        oracle=lambda i:range((i//3+1)*3,n)
    elif kind=="diamond":
        edges=[tuple(j for j in (i+1,i+2) if j<n) if i%4==0 else
               (i//4*4+3,) if i%4 in (1,2) else (i+1,) if i+1<n else () for i in range(n)]
        oracle=lambda i:range(i+(1 if i%4!=1 else 2),n)
    elif kind=="dense":
        edges=[range(i+1,n) for i in range(n)]
        oracle=lambda i:range(i+1,n)
    else:
        edges=[tuple(j for j in (2*i+1,2*i+2) if j<n) for i in range(n)]
        def oracle(i):
            return [j for j in range(i+1,n) if (j+1) >> ((j+1).bit_length()-(i+1).bit_length()) == i+1]
    approved=[int(i%5 in (0,1,2)) for i in range(n)]
    covered=[a*int(i%7!=0) for i,a in enumerate(approved)]
    expected=[]
    for i in range(n):
        reach=oracle(i)
        expected.append((sum(approved[j] for j in reach),sum(covered[j] for j in reach)))
    return edges,approved,covered,expected


def project(mode, rows, width, repeats):
    target_type="test_case" if mode=="test" else "component"
    title='  =𝄞 Ω, "quoted"\n' * repeats
    targets=[dict(id=f"DEMO-{'TST' if mode=='test' else 'CMP'}-{i:03d}",title=title,type=target_type,status="approved",
                  method="manual" if mode=="test" else None,level="unit" if mode=="test" else None,
                  eligible=True if mode=="test" else None) for i in range(1,width+1)]
    direct=mode=="test"
    agg=dict(**ratio(rows if direct else 0,rows),uncovered=0 if direct else rows,
             excluded=dict(draft=0,in_review=0,obsolete=0),missing=dict(no_test_links=0 if direct else rows,ineligible_only=0),
             methods=dict(manual_only=rows if direct else 0,automated_only=0,both=0,uncovered=0 if direct else rows))
    scope=dict(kind="complete",id=None,include_descendants=False,
               population={k:[] for k in ("namespace","milestone","tag","allocated_to","addresses")},
               rows=dict(status=[],coverage=[],search=None),
               targets={k:[] for k in ("status","method","level","id","type")})
    metadata=dict(traceability_version="0.1",tool_version="design",project="Example",
                  matrix="requirement-to-"+mode,sources=[dict(key="demo",commit="1"*40,workspace="clean")],
                  scope=scope,global_coverage=agg,scoped_coverage=agg)
    def iterator():
        for i in range(1,rows+1):
            yield dict(id=f"DEMO-REQ-{i:03d}",title=title,status="approved",assessed=True,direct_covered=direct,
                       descendant_coverage=ratio(0,0),target_count=width,targets=targets)
    return metadata,iterator


def wire(value):
    return "" if value is None else str(value).lower() if isinstance(value,bool) else str(value)


def json_requirement(row):
    """Emit the logical row without holding its serialized target array."""
    yield b"{"
    for i, key in enumerate(sorted(row)):
        if i:
            yield b","
        yield canonical(key)[:-1]+b":"
        if key != "targets":
            yield canonical(row[key])[:-1]
            continue
        yield b"["
        last = ""
        shown = 0
        for target in row[key]:
            assert target["id"] > last
            if shown:
                yield b","
            yield canonical(target)[:-1]
            shown += 1
            last = target["id"]
        assert shown <= row["target_count"]
        yield b"]"
    yield b"}"


def output(metadata, rows, fmt):
    if fmt=="json":
        yield b"{"
        for key in sorted([*metadata,"requirements"]):
            if key!=min([*metadata,"requirements"]):
                yield b","
            yield canonical(key)[:-1]+b":"
            if key=="requirements":
                yield b"["
                for i,row in enumerate(rows()):
                    if i:
                        yield b","
                    yield from json_requirement(row)
                yield b"]"
            else:
                yield canonical(metadata[key])[:-1]
        yield b"}\n"
    else:
        cell=io.StringIO(newline="")
        writer=csv.writer(cell,quoting=csv.QUOTE_ALL,lineterminator="\n")
        def line(row):
            cell.seek(0)
            cell.truncate()
            writer.writerow(map(wire,row))
            return cell.getvalue().encode()
        yield line(HEADER)
        yield line(["metadata",canonical(metadata)[:-1].decode(),*([""]*17)])
        for row in rows():
            d=row["descendant_coverage"]
            fields=[row["id"],guard(row["title"]),row["status"],row["assessed"],row["direct_covered"],
                    d["covered"],d["assessed"],d["percent"],row["target_count"]]
            shown = False
            for t in row["targets"]:
                shown = True
                yield line(["relationship","",*fields,"visible",t["id"],guard(t["title"]),t["type"],
                            t["status"],t["method"],t["level"],t["eligible"]])
            if not shown:
                visibility = "hidden" if row["target_count"] else "absent"
                yield line(["relationship","",*fields,visibility,*([""]*7)])


class ProjectionMismatch(ValueError):
    """The staged rendition does not account for the authorized projection."""


def verified_rows(rows, expected_rows):
    """Compare two independent cursors without collecting a full row or target list."""
    missing = object()
    previous = ""
    for row, expected in zip_longest(rows, expected_rows, fillvalue=missing):
        if row is missing or expected is missing:
            raise ProjectionMismatch("row population")
        if ({k:v for k,v in row.items() if k != "targets"}
                != {k:v for k,v in expected.items() if k != "targets"} or row["id"] <= previous):
            raise ProjectionMismatch("row identity, order or values")
        previous = row["id"]
        def targets(actual, authorized, total):
            last = ""
            count = 0
            for target, wanted in zip_longest(actual, authorized, fillvalue=missing):
                if target is missing or wanted is missing or target != wanted or target["id"] <= last:
                    raise ProjectionMismatch("visible target population")
                last = target["id"]
                count += 1
                if count > total:
                    raise ProjectionMismatch("authoritative target count")
                yield target
        yield dict(row,targets=targets(row["targets"],expected["targets"],row["target_count"]))


def deliver_projection(metadata, rows, expected_rows, fmt, stdout, stderr, factory=tempfile.TemporaryFile):
    payload = output(metadata,lambda:verified_rows(rows(),expected_rows()),fmt)
    result = staged_delivery(payload,stdout,factory)
    if result:
        stderr.write(b"Traceability output could not be delivered.\n")
    return result


def checked_write(sink,data):
    view=memoryview(data)
    while view:
        progress=sink.write(view)
        if progress is None or progress<=0 or progress>len(view):
            raise OSError("no output progress")
        view=view[progress:]


def staged_delivery(payload, sink, factory=tempfile.TemporaryFile):
    try:
        with factory() as staging:
            for part in payload:
                checked_write(staging,part)
            staging.flush()
            staging.seek(0)
            while chunk:=staging.read(65536):
                checked_write(sink,chunk)
            sink.flush()
    except (OSError, ProjectionMismatch):
        return 2
    return 0


def fault_checks():
    class Short(io.BytesIO):
        def write(self, data):
            return super().write(data[:7])
    class NoProgress(io.BytesIO):
        def write(self, data):
            return 0
    class FlushFault(io.BytesIO):
        def flush(self):
            raise OSError("forced flush failure")
    class StageFault(io.BytesIO):
        def write(self, data):
            raise OSError("forced disk-full")
    for kind, factory, expected, delivered in [
        (Short,tempfile.TemporaryFile,0,120000), (NoProgress,tempfile.TemporaryFile,2,0),
        (FlushFault,tempfile.TemporaryFile,2,120000), (Short,StageFault,2,0),
        (Short,FlushFault,2,0),
    ]:
        sink=kind()
        assert staged_delivery([b"a"*120000],sink,factory)==expected and len(sink.getvalue())==delivered
    with open("/dev/full","wb") as full:
        assert staged_delivery([b"x"*120000],full)==2
    child=subprocess.Popen([sys.executable,__file__,"pipe"],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    assert len(child.stdout.read(4096))==4096
    child.stdout.close()
    assert child.stderr.read()==b"Traceability output could not be delivered.\n"
    assert child.wait()==2
    print("short writes, lost progress, failed flush, staging write/flush, /dev/full and real closed pipe passed")


def exports():
    for mode in ("test","allocation"):
        metadata,rows=project(mode,180,120,40)
        for fmt in ("json","csv"):
            start=time.perf_counter()
            with tempfile.TemporaryFile() as staging:
                digest=sha256()
                for part in output(metadata,rows,fmt):
                    checked_write(staging,part)
                    digest.update(part)
                staging.flush()
                size=staging.tell()
                staging.seek(0)
                if fmt=="json":
                    result=json.load(staging)
                    assert dict((k,v) for k,v in result.items() if k!="requirements")==metadata
                    assert len(result["requirements"])==180
                    for observed,expected in zip(result["requirements"],rows(),strict=True):
                        assert observed==expected
                else:
                    parsed=csv.reader(io.TextIOWrapper(staging,encoding="utf-8",newline=""))
                    assert next(parsed)==HEADER
                    first=next(parsed)
                    assert first==["metadata",canonical(metadata)[:-1].decode(),*([""]*17)]
                    for row in rows():
                        d=row["descendant_coverage"]
                        for target in row["targets"]:
                            cells=next(parsed)
                            expected=["relationship","",row["id"],guard(row["title"]),row["status"],
                                      str(row["assessed"]).lower(),str(row["direct_covered"]).lower(),
                                      str(d["covered"]),str(d["assessed"]),d["percent"] or "",
                                      str(row["target_count"]),"visible",target["id"],guard(target["title"]),
                                      target["type"],target["status"],target["method"] or "",target["level"] or "",
                                      "" if target["eligible"] is None else str(target["eligible"]).lower()]
                            assert cells==expected
                    assert next(parsed,None) is None
            print(mode,fmt,size,digest.hexdigest(),round(time.perf_counter()-start,3),flush=True)


def authored_size(edges,approval):
    """Count legal flow-style YAML bytes via JSON-subset authoring, in fixed bundles."""
    prefix=b'{"schema_version":"0.1","artifacts":['
    max_file=1024*1024
    bundles=[]
    length=len(prefix)+3
    for i, children in enumerate(edges):
        identity=f"DEMO-REQ-{i+1:03d}"
        parents=[]
        # Reverse orientation is immaterial to serialized bytes. Reverse all arrows
        # and verify with the same DAG topology counts in the benchmark model.
        for child in children:
            parents.append(dict(type="derives_from",target=f"DEMO-REQ-{child+1:03d}"))
        record=dict(id=identity,type="requirement",title="Measured requirement",description="Fixture.",
                    status="approved" if approval[i] else "draft",relationships=parents)
        size=len(canonical(record))
        if length+size>max_file:
            bundles.append(length)
            length=len(prefix)+3
        length+=size
    bundles.append(length)
    assert max(bundles)<=5*1024*1024 and sum(bundles)<100*1024*1024 and len(bundles)<=10000
    return len(bundles),max(bundles),sum(bundles)


def main():
    if len(sys.argv)>1 and sys.argv[1]=="pipe":
        # Unbuffered duplicate avoids a second interpreter-shutdown flush.
        with os.fdopen(os.dup(1),"wb",buffering=0) as sink:
            result=staged_delivery([b"x"*65536]*32,sink)
        if result:
            print("Traceability output could not be delivered.",file=sys.stderr)
        return result
    for kind in ("chain","tree","layered","diamond","dense"):
        edges,approval,coverage,expected=workload(kind)
        before=time.perf_counter()
        assert counts(edges,approval,coverage)==expected
        traversal=time.perf_counter()-before
        before=time.perf_counter()
        assert union_counts(edges,approval,coverage)==expected
        batch=time.perf_counter()-before
        print(kind,len(edges),sum(map(len,edges)),round(traversal,3),round(batch,3),
              resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,authored_size(edges,approval),flush=True)
    fault_checks()
    exports()
    print("peak RSS KiB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
