"""Validate the historical-compatible subset of generated acceptance fixture roots."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CHECKS = {'all-types':(11,1),'minimal':(1,0),'execution':(3,0),'catalogue':(9,2),
          'diamond':(4,0),'hierarchy':(5,0),'config-0.1':(1,0),'config-0.2':(1,0)}

def run(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, capture_output=True, **kwargs)

cli = str(Path(sys.argv[1]).resolve())
with tempfile.TemporaryDirectory(prefix='m3-accept-fixtures-') as tmp:
    folder=Path(tmp)/'inputs'
    print(run(sys.executable,str(Path(__file__).with_name('acceptance_inputs.py')),str(folder)).stdout.strip())
    for name,(artifacts,warnings) in CHECKS.items():
        cwd=folder/name
        run('git','init','-q',cwd=cwd)
        run('git','add','.',cwd=cwd)
        env=os.environ | {'GIT_AUTHOR_DATE':'2026-12-10T00:00:00Z','GIT_COMMITTER_DATE':'2026-12-10T00:00:00Z'}
        run('git','-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','Fixture',cwd=cwd,env=env)
        process=run(cli,'validate','--project',str(cwd),'--format','json')
        report=json.loads(process.stdout)
        observed=report['summary']
        assert observed['artifacts']==artifacts and observed['warnings']==warnings and observed['errors']==0,(name,observed)
        ids=[r['record']['id'] for r in report['graph']['artifacts']]
        if name=='execution':
            assert ids==['EX-EXE-001','EX-REQ-001','EX-TST-001']
        print(name,process.returncode,artifacts,warnings,report['sources'][0]['commit'])
