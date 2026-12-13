"""Named native probes. Use the published ReqSpindle 0.3.1 wheel."""
from contextlib import ExitStack
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import traceback

from reqspindle.filesystem import open_directory
from reqspindle.report import Problem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "revision-3"))
import native as prior  # noqa: E402

GUIDES = ("agent-guide.md", "engineering-guide.md", "quick-start.md")
MANIFEST = "manifest.json"


class Skip(Exception):
    pass


def data(name, version):
    return f"{name}, version {version}\n".encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def manifest(version):
    return (json.dumps({"manifest_version":"0.1","guides":{
        name: {"exported_version": version, "sha256":digest(data(name,version))}
        for name in GUIDES}}, separators=(",",":"))+"\n").encode()


def put(root, name, content, replace=True):
    stage = root/".stage"
    if os.name == "nt":
        # Python os.replace uses MoveFileExW(REPLACE_EXISTING); os.rename uses
        # its no-replace form. Parent pins are held by the caller.
        with stage.open("xb") as file:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        (os.replace if replace else os.rename)(stage,root/name)
    else:
        with open_directory(root) as directory:
            fd = directory.descriptor
            handle = os.open(".stage",os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
            with os.fdopen(handle,"wb") as file:
                file.write(content)
                file.flush()
                os.fsync(file.fileno())
            if replace:
                os.replace(".stage",name,src_dir_fd=fd,dst_dir_fd=fd)
            else:
                try:
                    os.link(".stage",name,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
                finally:
                    os.unlink(".stage",dir_fd=fd)


def observe(directory, name):
    with directory.file(name) as (stream, info):
        return info.st_dev, info.st_ino, stream.read()


def provision(root):
    for name in GUIDES:
        (root/name).write_bytes(data(name,"1.0"))
    (root/MANIFEST).write_bytes(manifest("1.0"))


def update(root, *, force=False, interrupt=False, interfere=None):
    guide = GUIDES[0]
    with open_directory(root) as directory:
        first_guide, first_manifest = (observe(directory,name) for name in (guide,MANIFEST))
        last = json.loads(first_manifest[2])
        modified = digest(first_guide[2]) != last["guides"][guide]["sha256"]
        if modified and not force:
            return 1
        if interfere:
            interfere()
        if (observe(directory,guide),observe(directory,MANIFEST)) != (first_guide,first_manifest):
            return 2
        put(root,guide,data(guide,"2.0"))
        if interrupt:
            os._exit(73)
        assert observe(directory,MANIFEST) == first_manifest
        assert observe(directory,guide)[2] == data(guide,"2.0")
        last["guides"][guide] = {"exported_version":"2.0","sha256":digest(data(guide,"2.0"))}
        put(root,MANIFEST,(json.dumps(last,separators=(",",":"))+"\n").encode())
    return 0


def restart(root):
    provision(root)
    original = (root/MANIFEST).read_bytes()
    guide = GUIDES[0]
    os.link(root/guide,root/"unrelated-hardlink")
    for mode,status in (("interrupt",73),("ordinary",1),("force",0)):
        result = subprocess.run([sys.executable,__file__,"child",str(root),mode],check=False)
        assert result.returncode == status
        assert (root/guide).read_bytes() == data(guide,"2.0")
        assert (root/"unrelated-hardlink").read_bytes() == data(guide,"1.0")
        assert all((root/name).read_bytes() == data(name,"1.0") for name in GUIDES[1:])
        if mode != "force":
            assert (root/MANIFEST).read_bytes() == original
        else:
            assert json.loads((root/MANIFEST).read_bytes())["guides"][guide]["sha256"] == digest(data(guide,"2.0"))


def interference(root, name):
    provision(root)
    other = MANIFEST if name == GUIDES[0] else GUIDES[0]
    other_bytes = (root/other).read_bytes()
    assert update(root,force=True,interfere=lambda: (root/name).write_bytes(b"observed interference")) == 2
    assert (root/name).read_bytes() == b"observed interference"
    assert (root/other).read_bytes() == other_bytes


def git(root, *args, data=None):
    return subprocess.check_output(["git","-C",str(root),*args],input=data)


def source(root):
    git(root,"init","-q")
    oid = git(root,"hash-object","-w","--stdin",data=b"native packed object")
    git(root,"pack-objects",str(root/".git/objects/pack/pack"),data=oid)
    pair = sorted(p for p in (root/".git/objects/pack").iterdir() if p.suffix in {".idx",".pack"})
    assert len(pair) == 2 and {p.suffix for p in pair} == {".idx",".pack"}
    with ExitStack() as stack:
        scanned = stack.enter_context(open_directory(root))
        for name in (".git","objects","pack"):
            scanned = stack.enter_context(scanned.directory(name))
        before = {p.name:observe(scanned,p.name) for p in pair}
        with scanned.file(pair[0].name) as (stream, info):
            replacement = pair[0].with_name("replacement")
            replacement.write_bytes(stream.read()+b"changed")
            if os.name == "nt":
                try:
                    os.replace(replacement,pair[0])
                except OSError as error:
                    assert error.winerror in (5,32)
                else:
                    raise AssertionError("Windows source-file pin did not prevent replacement")
        os.replace(replacement,pair[0])
        assert observe(scanned,pair[0].name) != before[pair[0].name]
        assert observe(scanned,pair[1].name) == before[pair[1].name]
        print("pack and index SHA256", *(digest(value[2]) for value in before.values()))


def redirect(root, kind):
    git(root,"init","-q")
    objects = root/".git"/"objects"
    sibling = root/"outside"
    objects.rename(sibling)
    if kind == "junction":
        # Names are locally generated by TemporaryDirectory, never repository data.
        result = subprocess.run(["cmd.exe","/d","/c","mklink","/J",str(objects),str(sibling)],
                                capture_output=True,text=True)
        if result.returncode:
            raise Skip("junction setup failed: "+result.stdout+result.stderr)
    else:
        try:
            objects.symlink_to(sibling,target_is_directory=True)
        except OSError as error:
            raise Skip("symlink setup failed: "+str(error)) from error
    try:
        try:
            with open_directory(root) as directory, directory.directory(".git") as metadata:
                with metadata.directory("objects"):
                    raise AssertionError("redirected objects admitted")
        except Problem as error:
            assert str(error) == "PATH_UNSAFE"
    finally:
        if kind == "junction":
            objects.rmdir()
        else:
            objects.unlink()


def posix_replace(root):
    guide = root/"guide"
    with guide.open("xb") as stream:
        stream.write(b"old")
    try:
        guide.open("xb")
    except FileExistsError:
        pass
    else:
        raise AssertionError("exclusive write opened existing guide")
    os.link(guide,root/"unrelated-hardlink")
    put(root,"guide",b"new")
    assert guide.read_bytes() == b"new" and (root/"unrelated-hardlink").read_bytes() == b"old"
    managed = root/"managed"
    managed.mkdir()
    with open_directory(managed) as anchored:
        original = os.fstat(anchored.descriptor)
        moved = root/"moved"
        managed.rename(moved)
        managed.mkdir()
        with open_directory(managed) as reopened:
            assert not os.path.samestat(original,os.fstat(reopened.descriptor))
        assert not list(moved.iterdir()) and not list(managed.iterdir())


def campaign():
    print(platform.platform(),sys.version.split()[0],shutil.which("git"),
          subprocess.check_output(["git","--version"],text=True).strip())
    print("ReqSpindle",importlib.metadata.version("reqspindle"))
    cases = {
        "source_regular_pair_and_recheck": source,
        "source_symlink": lambda root:redirect(root,"symlink"),
        "guide_readback_after_process_interruption": restart,
        "observed_guide_interference": lambda root:interference(root,GUIDES[0]),
        "observed_manifest_interference": lambda root:interference(root,MANIFEST),
    }
    if os.name == "nt":
        cases["source_junction"] = lambda root:redirect(root,"junction")
        cases["native_create_replace_missing_hardlink_pinning_reparse"] = prior.windows
    else:
        cases["native_missing_and_no_clobber"] = prior.posix
        cases["native_exclusive_replace_hardlink_relocation"] = posix_replace
        print("NOT_APPLICABLE Windows junction and share-delete")
    fail = False
    for name, run in cases.items():
        try:
            with tempfile.TemporaryDirectory(prefix="rsp-native-") as path:
                run(Path(path).resolve())
        except (Skip,SystemExit) as error:
            print("SKIP",name,str(error),flush=True)
            fail=True
        except Exception:
            print("FAIL",name,flush=True)
            traceback.print_exc()
            fail=True
        else:
            print("PASS",name,flush=True)
    return int(fail)


if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="child":
        mode = sys.argv[3]
        sys.exit(update(Path(sys.argv[2]),force=mode=="force",interrupt=mode=="interrupt"))
    sys.exit(campaign())
