import hashlib
import json
from pathlib import Path
import platform
import subprocess
import time

base=Path('/tmp/reqspindle-m3-planning')
fixtures=('approved','workload-M')
out=[]
for project in fixtures:
    command=[str(base/'venv/bin/reqspindle'),'validate','--project',str(base/project),'--format','json']
    runs=[]
    for i in range(6):
        started=time.perf_counter_ns()
        p=subprocess.run(command,capture_output=True,check=True)
        elapsed=time.perf_counter_ns()-started
        assert not p.stderr
        rec=json.loads(p.stdout)
        observed={'summary':rec['summary'],'edges':sum(len(a['record'].get('relationships', [])) for a in rec['graph']['artifacts']),
                  'sha256':hashlib.sha256(p.stdout).hexdigest(),'provenance':rec['sources'],'exit':p.returncode}
        want=(339,797) if project=='approved' else (1000,5000)
        assert observed['summary']['artifacts']==want[0] and observed['edges']==want[1]
        runs.append({'wall_ns':elapsed,'warmup':i==0,**observed})
    assert len({r['sha256'] for r in runs})==1
    out.append({'fixture':project,'command':command,'observations':runs})
print(json.dumps({'python':platform.python_version(),'kernel':platform.platform(),'cgroup_cpu':Path('/sys/fs/cgroup/cpu.max').read_text().strip(),
    'cgroup_memory':Path('/sys/fs/cgroup/memory.max').read_text().strip(),'scope':'released M2 only; wall time calibration sanity check','runs':out},indent=2))
