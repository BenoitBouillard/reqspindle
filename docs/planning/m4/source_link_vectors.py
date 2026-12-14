"""Compare the design experiment to the released source link helper."""
from contextlib import ExitStack
from unittest.mock import patch

from reqspindle.portal.options import source_link as released, uri

from oracles import source_link, valid_ref


def observed(helper, template, path, source, commit):
    try:
        return helper(template,path=path,source=source,revision=commit)
    except (ValueError, AssertionError, KeyError):
        return None


def main():
    path="missing/a #25%é!'().py"
    selector="<script>opaque::case[x]</script>"
    commit="ab"*20
    base="https://example.test/{source}/{revision}/{path}"
    suffix="/demo/"+commit+"/missing/a%20%2325%25%C3%A9%21%27%28%29.py"
    assert valid_ref(path,selector)
    conditions=[
        (base,"https://example.test"+suffix),
        ("https://example.test/blob/{revision}?file={path}","https://example.test/blob/"+commit+"?file="+suffix.split(commit+"/")[1]),
        (base+"/{UNDECLARED}",None),(base+"/{undeclared}",None),
        ("https://{source}.test/{revision}/{path}",None),
        ("https://u@x.test/{revision}/{path}",None),
        ("https://x.test/{revision}#{path}",None),
        ("https://x.test/{revision}/{path}/%0a",None),
        ("https://x.test/static",None),
        ("https://x.test/{revision}/{path}/%",None),
    ]
    def integration(template, *, path, source, revision):
        href=source_link(template,path,source,revision)
        assert uri(href)
        return href
    with ExitStack() as stack:
        # Only structured strings enter the two helpers. A path probe, execution
        # or fetch fails the vector before it could acquire authority.
        for point in ("builtins.open","os.open","os.stat","os.lstat","pathlib.Path.exists",
                      "subprocess.Popen","socket.create_connection","urllib.request.urlopen"):
            stack.enter_context(patch(point,side_effect=RuntimeError("unexpected external action: "+point)))
        for template,want in conditions:
            assert observed(released,template,path,"demo",commit)==want,(template,"released")
            assert observed(integration,template,path,"demo",commit)==want,(template,"design")

        def display(workspace, enabled):
            href = released(base,source="demo",revision=commit,path=path) if enabled else None
            return dict(path=path,selector=selector,href=href,committed_head_notice=workspace=="dirty")
        clean=display("clean",True)
        dirty=display("dirty",True)
        disabled=display("dirty",False)
        assert not clean["committed_head_notice"] and dirty["committed_head_notice"]
        assert clean["href"]==dirty["href"]=="https://example.test"+suffix
        assert disabled["href"] is None and disabled["selector"]==selector and disabled["path"]==path
    print("Released template/URI parity and clean, dirty, disabled inert-reference checks passed")

if __name__=="__main__":
    main()
