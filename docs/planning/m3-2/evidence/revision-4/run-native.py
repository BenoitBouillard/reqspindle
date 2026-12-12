"""Install pinned probe dependencies and retain one native run with digests."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).parent
OUTPUT = Path(sys.argv[1])
OUTPUT.mkdir(exist_ok=True)
WHEEL = "reqspindle-0.3.1-py3-none-any.whl"
EXPECTED = "811bce46c5f2f5161ed5d2b995136dba8c1f7a4e370f6d5eecd57f2c7aa01dd1"


def run(*args, out="setup.txt"):
    with (OUTPUT/out).open("ab") as stream:
        return subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT).returncode


def main():
    status = 1
    try:
        version = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        (OUTPUT/"environment.json").write_text(json.dumps({
            "revision":version,"platform":platform.platform(),"python":sys.version,
            "git":subprocess.check_output(["git","--version"],text=True).strip(),
            "wheel_sha256":EXPECTED},indent=2)+"\n",encoding="utf-8")
        request = "https://github.com/BenoitBouillard/reqspindle/releases/download/v0.3.1/"+WHEEL
        with urllib.request.urlopen(request,timeout=60) as response:
            wheel = response.read(2<<20)
        assert hashlib.sha256(wheel).hexdigest()==EXPECTED
        path = OUTPUT/WHEEL
        path.write_bytes(wheel)
        if run(sys.executable,"-m","pip","install","--disable-pip-version-check","--no-deps",
               "-r",str(ROOT/"native-requirements.txt"),str(path)):
            raise RuntimeError("pinned install failed")
        if run(sys.executable,"-m","pip","check"):
            raise RuntimeError("dependency check failed")
        run(sys.executable,"-m","pip","freeze",out="versions.txt")
        status = run(sys.executable,str(ROOT/"native.py"),out="mechanisms.txt")
    except Exception as error:
        (OUTPUT/"unexecuted.txt").write_text("UNEXECUTED native mechanisms: "+str(error)+"\n",encoding="utf-8")
    finally:
        rows = [hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name
                for p in sorted(OUTPUT.iterdir()) if p.is_file() and p.name != "SHA256SUMS"]
        (OUTPUT/"SHA256SUMS").write_text("\n".join(rows)+"\n",encoding="utf-8")
    return status


if __name__=="__main__":
    sys.exit(main())
