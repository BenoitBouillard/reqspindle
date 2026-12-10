"""Planning audit for corrected fixtures, filter sets and independent evidence gating."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from disclosure_probe import load

PLAN=Path(__file__).resolve().parents[1]
def out(*cmd,**kwargs):
    return subprocess.check_output(cmd,**kwargs)
def tree(path):
    return {f.relative_to(path).as_posix():sha256(f.read_bytes()).hexdigest()
            for f in path.rglob('*') if f.is_file()}
def gate(required, receipts, candidate, fixture, environment):
    valid={}
    for r in receipts:
        if (r['candidate'],r['fixture'],r['environment'])!=(candidate,fixture,environment):
            continue
        if r['id'] in valid and valid[r['id']]!=r['status']:
            valid[r['id']]='ERROR'
        else:
            valid[r['id']]=r['status']
    results={item:valid.get(item,'NOT_RUN') for item in required}
    return all(v=='PASS' for v in results.values()),results

with tempfile.TemporaryDirectory(prefix='m3-accept-r1-') as tmp:
    tmp=Path(tmp)
    script=str(PLAN/'evidence/acceptance_inputs.py')
    for i in ('a','b'):
        out(sys.executable,script,str(tmp/i))
    assert tree(tmp/'a')==tree(tmp/'b')
    def snapshots(name):
        return json.loads((tmp/'a'/name/'docs/records.yaml').read_bytes())['artifacts']
    for name in ('r2-15-counts','r2-19-facets','r2-23-relations','r2-24-relations','r2-25-canonical-diamond','r2-39-scope'):
        project=tmp/'a'/name
        for args in (['init','-q'],['add','.'],['-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','Fixture']):
            out('git','-C',str(project),*args)
        report=json.loads(out(sys.argv[1],'validate','--project',str(project),'--format','json'))
        assert report['summary']['errors']==0
    f=snapshots('r2-15-counts')
    assert [r['type'] for r in f].count('actor')==1 and [r['type'] for r in f].count('requirement')==3
    assert sum(e['type']=='derives_from' for r in f for e in r.get('relationships',[]))==2
    f=snapshots('r2-19-facets')
    assert sorted((r['id'] for r in f if r['title']=='Motor' and r['status']=='approved' and
                   set(r['tags'])&{'motor','power'}),reverse=True)==['EX-REQ-002','EX-REQ-001']
    for name,v in [('r2-23-relations',2),('r2-24-relations',3)]:
        f=snapshots(name)
        like=[(r['id'],e['type']) for r in f for e in r.get('relationships',[]) if e['target']=='EX-REQ-001']
        assert len(like)==v and ('EX-TST-001','verifies') in like
    print(len(tree(tmp/'b')),'identical fixture files across two materializations; six corrected M2 roots accepted')

data=load('r2-44-feedback.json')
combined=[r['id'] for r in data['revisions'] if (r['contributor'],r['priority'],r['target'])==('Ada','high','A')]
assert combined==data['expected']['combined']
reviews={r['id']:r for r in data['reviews']}
for state,selected in data['select'].items():
    for field in ('progress','disposition'):
        for value,want in data['expected'][state][field].items():
            assert [r for r,review in selected.items() if reviews[review][field]==value]==want
assert set(combined)-set(data['select']['clear'])=={'R1'}
print('R2-44 combined filter and exact reviewer-selected X, Y and cleared sets verified')

required=['manual-review','physical-device','automated-ci']
receipts=[{'id':i,'status':'PASS','candidate':'commit-tree','fixture':'payload','environment':'axis'} for i in required]
assert gate(required,receipts,'commit-tree','payload','axis')[0]
for index,receipt in enumerate(receipts):
    assert gate(required,receipts[:index]+receipts[index+1:],'commit-tree','payload','axis')==(False,
        {i:'NOT_RUN' if i==receipt['id'] else 'PASS' for i in required})
    for status in ('FAIL','SKIP','ERROR'):
        modified=receipts[:index]+[receipt|{'status':status}]+receipts[index+1:]
        approved,actual=gate(required,modified,'commit-tree','payload','axis')
        assert not approved and actual[receipt['id']]==status
    wrong=receipts[:index]+[receipt|{'candidate':'other-tree'}]+receipts[index+1:]
    assert gate(required,wrong,'commit-tree','payload','axis')[1][receipt['id']]=='NOT_RUN'
print('Missing, failed, skipped, errored and misbound receipts block rollup independently')
