from pathlib import Path
from collections import Counter, defaultdict
import json,re,subprocess
import yaml
from reqspindle.schema import VERSIONED_SCHEMAS,validator

ev=Path(__file__).parent
repo=ev.parent/'spec'
def git(*args):
    return subprocess.check_output(['git',*args],cwd=repo,text=True)
def load(name,kind,ver):
    d=json.loads((ev/f'{name}.json').read_bytes())
    validator(VERSIONED_SCHEMAS[kind,ver]).validate(d)
    return d
old=load('m2-validation','report','0.2')
new=load('corrected-validation','report','0.2')
rules=load('rules','rules','0.1')
p1=load('m2-policies','policies','0.1')
p2=load('corrected-policies','policies','0.1')
assert len(rules['rules'])==43 and p1==p2
assert new['diagnostics']==old['diagnostics']
assert (ev/'corrected-validation.json').read_bytes()==(ev/'corrected-repeat.json').read_bytes()
v=validator(VERSIONED_SCHEMAS['artifacts','0.1'])
types={}
for line in (repo/'docs/architecture/traceability.md').read_text().splitlines():
    p=line.split('|')
    if len(p)>4 and p[1].strip().startswith(chr(96)):
        types[p[1].strip().strip(chr(96))]=tuple(set(re.findall(chr(96)+r'(\w+)'+chr(96),c)) for c in p[2:4])
assert len(types)==9
def index(d):
    assert d['evaluation_complete'] and d['diagnostics_complete']
    assert d['status']=='success' and d['integrity']=='valid' and d['policy_compliance']=='non_compliant'
    assert d['effective_policies']==p1['effective_policies'] and d['waivers']==[] and len(d['policy_results'])==15
    a=d['graph']['artifacts']
    records={e['record']['id']:e['record'] for e in a}
    assert len(records)==len(a)==d['summary']['artifacts']
    reverse=defaultdict(set)
    edge_count=0
    for s,record in records.items():
        edges=[(e['type'],e['target']) for e in record.get('relationships',[])]
        assert len(edges)==len(set(edges))
        for i,(k,t) in enumerate(edges):
            assert s!=t and record['type'] in types[k][0] and records[t]['type'] in types[k][1]
            reverse[t].add((s,i))
            edge_count+=1
    assert set(records)==set(d['graph']['incoming'])
    for t,refs in d['graph']['incoming'].items():
        assert reverse[t]=={(ref['source'],ref['edge_index']) for ref in refs}
        assert len(reverse[t])==len(refs)
    print(d['sources'],d['summary'],edge_count,d['diagnostic_counts'],dict(Counter(x['code'] for x in d['diagnostics'])))
    return records
a,b=index(old),index(new)
locations=defaultdict(set)
for e in new['graph']['artifacts']:
    locations[e['location']['path']].add(e['record']['id'])
ids=[]
for path,from_graph in locations.items():
    text=(repo/path).read_text()
    d=yaml.safe_load(text.split('---',2)[1] if path.endswith('.md') else text)
    v.validate(d)
    found=[x['id'] for x in d['artifacts']]
    assert set(found)==from_graph
    ids.extend(found)
assert len(ids)==len(set(ids))==len(b)
assert len(locations)==new['summary']['files']
reqs={k:r for k,r in b.items() if r['type']=='requirement' and r.get('milestone')=='M3'}
tests={k:r for k,r in b.items() if r['type']=='test_case' and r.get('milestone')=='M3'}
changed=[k for k in a if a[k]!=b[k]]
new_ids=set(b)-set(a)
assert all(b[k]['status']=='draft' for k in new_ids|set(changed))
assert all(a[k]['status']=='draft' for k in changed)
assert set(changed)&{k for k,v in a.items() if v['type']=='requirement'}=={f'RSP-REQ-{i:03d}' for i in range(16,24)}
covered={e['target'] for t in tests.values() for e in t['relationships'] if e['type']=='verifies'}
assert set(reqs)<=covered
for r in reqs.values():
    assert {e['type'] for e in r['relationships']} >= {'addresses','allocated_to'}
print('Artifacts changed:',changed)
print('New artifacts:',Counter(b[k]['type'] for k in new_ids))
print('Verified M3 requirements/tests/typed verifies/linked origins/linked allocations:',len(reqs),len(tests),sum(len(t['relationships']) for t in tests.values()),sum(e['type']=='addresses' for r in reqs.values() for e in r['relationships']),sum(e['type']=='allocated_to' for r in reqs.values() for e in r['relationships']))
assert len(reqs)==47 and len(tests)==42
print('Test methods:',Counter(t['method'] for t in tests.values()))
assert not git('diff','v0.2.0','HEAD','--','src','schemas','.github','pyproject.toml','setup.py','MANIFEST.in','tests/m2','tests/unit','tests/integration','tests/acceptance/m1.yaml','tests/acceptance/m2.yaml','scripts','reqspindle.yaml','AGENTS.md','docs/reviews/m1-acceptance.md','docs/reviews/m2-acceptance.md','docs/verification/m2')
matrix=repo/'docs/verification/m3-acceptance-matrix.md'
number=re.compile(r'^\| ((?:NI|CFG-A|BLD-A|ST-A|SEC|UI|FS|DET|CI|QA|WS|CT|FB|BASE)-?\d+) \|')
rows={}
for line in matrix.read_text().split('## Supplementary independent criteria')[0].splitlines():
    m=number.match(line)
    if m:
        cid=m.group(1)
        destination=re.search(r'\]\(([^)]+)\)',line).group(1)
        cases=set(re.findall(r'TST-\d{3}',line.split('|')[3]))
        assert cid not in rows
        rows[cid]=cases
        assert sum(entry.startswith(f'| {cid} |') for entry in (matrix.parent/destination).read_text().splitlines())==(2 if cid.startswith('BASE-') else 1)
actual=defaultdict(set)
for k,t in tests.items():
    for expected in t['expected']:
        m=re.search(r'\b((?:NI|CFG-A|BLD-A|ST-A|SEC|UI|FS|DET|CI|QA|WS|CT|FB|BASE)-?\d+)\b',expected)
        assert m, (k,expected)
        assert m.group(1) not in actual or k[4:] not in actual[m.group(1)]
        actual[m.group(1)].add(k[4:])
assert len(rows)==94 and set(rows)==set(actual)
for key in rows:
    if rows[key]!=actual[key]:
        print('Matrix mismatch:',key,'missing:',sorted(rows[key]-actual[key]),'extra:',sorted(actual[key]-rows[key]))
print('Unique criteria:', len(rows), 'methods/references:',sum(map(len,rows.values())), 'IDs per family:',dict(Counter(k.split('-')[0] for k in rows)))
for t in tests.values():
    assert t['status']=='draft'
print('Protected paths and bidirectional case links verified')
decision=repo/'docs/planning/m3-decisions.md'
assert re.findall(r'^## M3-D(\d{2}) ',decision.read_text(),re.M)==[f'{i:02}' for i in range(1,52)]
assert not git('diff','b3b8388','HEAD','--','docs/planning/m3-decisions.md')
print('51 decision IDs, register identical to approved decision baseline')
