"""Route-isolated Chromium experiment. No external traffic or product code."""
import csv
from hashlib import sha256
import io
import json
from urllib.parse import quote, urlsplit, parse_qs

from playwright.sync_api import sync_playwright

from capacity import HEADER, output, project
from oracles import HERE, canonical
from probe import guard


def main():
    js=(HERE/"browser_probe.js").read_text()
    docs,expected={},{}
    for mode in ("test","allocation"):
        meta,rows=project(mode,4,3,2)
        docs[mode]=dict(meta,requirements=list(rows()))
        for fmt in ("json","csv"):
            raw=b"".join(output(meta,rows,fmt))
            expected[mode+"-"+fmt]=dict(size=len(raw),sha256=sha256(raw).hexdigest())
    titles=["=1+1","'authored","\u2003\x01@value","😀 e\u0301","a,\"b\"\nc","\x85", "ordinary"]
    buffer=io.StringIO(newline="")
    csv.writer(buffer,quoting=csv.QUOTE_ALL,lineterminator="\n").writerows([guard(t)] for t in titles)
    expected["title_csv"]=sha256(buffer.getvalue().encode()).hexdigest()
    path="tests/a #25%é!'().py"
    expected["path"]=quote(path,safe="/")
    pad="x"*(1024*1024-256)
    def dispatch(route):
        url=urlsplit(route.request.url)
        if url.netloc!="localhost":
            return route.abort()
        if url.path=="/":
            return route.fulfill(content_type="text/html",body="<meta charset=utf-8><script>"+js+"</script>")
        if url.path=="/vectors":
            return route.fulfill(content_type="application/json",body=canonical(dict(documents=docs,header=HEADER,titles=titles,path=path)))
        if url.path.startswith("/part/"):
            index=int(url.path.split("/")[-1])
            if index==int(parse_qs(url.query)["fail"][0]):
                return route.fulfill(status=503,body="")
            title=("late only" if index==71 else "ordinary")+pad
            return route.fulfill(content_type="application/json",
                                 body=canonical(dict(index=index,generation_id="fixture-0",rows=[dict(id=f"REQ-{index:03}",title=title)])))
        return route.abort()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox","--enable-precise-memory-info"])
        page=browser.new_page()
        page.route("**/*",dispatch)
        page.goto("http://localhost/")
        result=page.evaluate("window.run()")
        assert result["downloads"]==expected
        print(browser.version,json.dumps(result,ensure_ascii=False,sort_keys=True))
        browser.close()

if __name__=="__main__":
    main()
