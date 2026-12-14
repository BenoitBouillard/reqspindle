"""Headless Chromium check for the changed compact hierarchy and export paths."""
import csv
from hashlib import sha256
import io
import json
from urllib.parse import quote, urlsplit

from playwright.sync_api import sync_playwright

from capacity import HEADER, output, project
from export_vectors import vectors
from oracles import HERE, canonical
from probe import guard
from stage_vectors import run

def joined_documents():
    """Independent scope oracle: ACT -> UC -> A, then A's descendant B."""
    base,_=project("test",0,0,1)
    scoped=dict(state="applicable",assessed=2,covered=1,uncovered=1,percent="50.00",
        excluded=dict(draft=0,in_review=0,obsolete=0),missing=dict(no_test_links=1,ineligible_only=0),
        methods=dict(manual_only=1,automated_only=0,both=0,uncovered=1))
    glob=dict(scoped,assessed=3,uncovered=2,percent="33.33",missing=dict(no_test_links=2,ineligible_only=0),
              methods=dict(scoped["methods"],uncovered=2))
    base.update(sources=[dict(key="demo",commit="a"*40,workspace="clean")],global_coverage=glob,scoped_coverage=scoped)
    base["scope"].update(kind="filtered",id="DEMO-ACT-001",include_descendants=True)
    none=dict(state="not_applicable",assessed=0,covered=0,percent=None)
    for mode, target in [
        ("test",dict(id="DEMO-TST-001",title='Quoted "test" Ω',status="approved",type="test_case",
                     method="manual",level="unit",eligible=True)),
        ("allocation",dict(id="DEMO-CMP-001",title="DEMO-CMP-001",status="approved",type="component",
                           method=None,level=None,eligible=None)),
    ]:
        first=dict(id="DEMO-REQ-001",title="Requirement DEMO-REQ-001",status="approved",assessed=True,
                   direct_covered=True,descendant_coverage=dict(state="applicable",assessed=1,covered=0,percent="0.00"),
                   target_count=1,targets=[target])
        second=dict(first,id="DEMO-REQ-002",title="Requirement DEMO-REQ-002",direct_covered=False,
                    descendant_coverage=none,target_count=0,targets=[])
        yield mode,dict(base,matrix="requirement-to-"+mode),[first,second]

def main():
    manifest,files=run()
    script="\n".join((HERE/f).read_text() for f in ("browser_probe.js","hierarchy_probe.js"))
    documents,expect,join={}, {}, {}
    def record(name,expected):
        expect[name]=dict(size=len(expected),sha256=sha256(expected).hexdigest())
    for name,(doc,golden) in vectors().items():
        documents[name]=doc
        for fmt,raw in golden.items():
            record(name+"-"+fmt,raw)
    for mode,meta,req in joined_documents():
        join[mode]=meta
        record("joined-"+mode+"-json",canonical(dict(meta,requirements=req)))
        record("joined-"+mode+"-csv",b"".join(output(meta,lambda:iter(req),"csv")))
    titles=["=1+1","'authored","\u2003\x01@value","😀 e\u0301","a,\"b\"\nc","\x85", "ordinary"]
    buffer=io.StringIO(newline="")
    csv.writer(buffer,quoting=csv.QUOTE_ALL,lineterminator="\n").writerows([guard(t)] for t in titles)
    expect["title_csv"]=sha256(buffer.getvalue().encode()).hexdigest()
    path="tests/a #25%é!'().py"
    expect["path"]=quote(path,safe="/")
    def dispatch(route):
        url=urlsplit(route.request.url)
        if url.netloc!="localhost":
            return route.abort()
        if url.path=="/":
            return route.fulfill(content_type="text/html",body="<meta charset=utf-8><script>"+script+"</script>")
        if url.path=="/vectors":
            return route.fulfill(content_type="application/json",body=canonical(
                dict(documents=documents,header=HEADER,titles=titles,path=path,join_metadata=join)))
        if url.path.startswith("/fixture/"):
            name=url.path.removeprefix("/fixture/")
            return route.fulfill(content_type="application/json",body=canonical(manifest) if name=="manifest.json" else files[name])
        return route.abort()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"])
        page=browser.new_page()
        page.route("**/*",dispatch)
        page.goto("http://localhost/")
        result=page.evaluate("window.runTargeted()")
        assert result==expect,(result,expect)
        print(browser.version,"hierarchy, late cancellation, and 12 compact JSON/CSV outputs matched")
        browser.close()

if __name__=="__main__":
    main()
