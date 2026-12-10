"""Freeze independently recomputable byte hashes for timed engineering fixture inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from disclosure_probe import FIXTURES, canonical

script=Path(__file__).with_name('engineering_workload.py')
result={}
with tempfile.TemporaryDirectory(prefix='m3-perf-engineering-') as tmp:
    for label in ('S','M','L','T'):
        raw=subprocess.check_output([sys.executable,str(script),label,str(Path(tmp)/label)])
        fixture=json.loads(raw)
        digest=lambda values: hashlib.sha256(canonical(values)).hexdigest()
        result[label]={'artifacts':fixture['artifacts'],'edges':fixture['edges'],
                      'source_files':len(fixture['files']),'input_manifest_sha256':digest(fixture['files']),
                      'query_expected_count':len(fixture['query_expected']),
                      'query_expected_order_sha256':digest(fixture['query_expected'])}
path=FIXTURES/'performance-engineering-manifest.json'
if '--write' in sys.argv:
    path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
else:
    assert result==json.loads(path.read_bytes())
print('Exact S/M/L/T timed input manifests and independent ordered query hashes matched')
