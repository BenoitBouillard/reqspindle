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
new=load('revised-validation','report','0.2')
rules=load('rules','rules','0.1')
p1=load('m2-policies','policies','0.1')
p2=load('revised-policies','policies','0.1')
assert len(rules['rules'])==43 and p1==p2
assert new['diagnostics']==old['diagnostics']
assert (ev/'revised-validation.json').read_bytes()==(ev/'revised-repeat.json').read_bytes()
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
second=load('fourth-validation','report','0.2')
c=index(second)
assert new['diagnostics']==second['diagnostics']
assert set(c)==set(b)
changed_since_fourth={k for k in c if c[k]!=b[k]}
assert all(c[k]['status']==b[k]['status']=='draft' for k in changed_since_fourth)
print('Changed records since fourth review:', sorted(changed_since_fourth))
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
assert len(reqs)==93 and len(tests)==88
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
    if int(k[-3:])>=76: continue
    for expected in t['expected']:
        m=re.match(r'(?:Criterion |Every applicable independently specified )([A-Z-]+\d+)',expected) or re.match(r'.*?\b((?:NI|CFG-A|BLD-A|ST-A|SEC|UI|FS|DET|CI|QA|WS|CT|FB|BASE)-?\d+)\b',expected)
        assert m, (k,expected)
        assert m.group(1) not in actual or k[4:] not in actual[m.group(1)]
        actual[m.group(1)].add(k[4:])
assert len(rows)==94 and set(rows)==set(actual)
mismatches = [(key, sorted(rows[key]-actual[key]), sorted(actual[key]-rows[key])) for key in rows if rows[key]!=actual[key]]
print('Matrix to legacy YAML reference mismatches (criterion, matrix-only, YAML-only):', mismatches)
assert not mismatches
print('Unique criteria:', len(rows), 'methods/references:',sum(map(len,rows.values())), 'IDs per family:',dict(Counter(k.split('-')[0] for k in rows)))
for t in tests.values():
    assert t['status']=='draft'
print('Protected paths checked; all legacy criterion references reciprocal')
decision=repo/'docs/planning/m3-decisions.md'
assert re.findall(r'^## M3-D(\d{2}) ',decision.read_text(),re.M)==[f'{i:02}' for i in range(1,54)]
assert decision.read_text()==git('show','58fbf01:docs/planning/m3-decisions.md')
add_req={f'RSP-REQ-{i:03d}' for i in range(104,150)}
add_test={f'RSP-TST-{i:03d}' for i in range(76,122)}
assert add_req <= set(c) and add_test <= set(c)
ref_lines=(repo/'docs/verification/m3-second-correction-criteria.md').read_text().splitlines()
table={}
for line in ref_lines:
    if not line.startswith('| R2-'): continue
    cid,origin,trace,owners,test,oracle=[v.strip() for v in line.strip('|').split('|')]
    req,parent=trace.split(' → ')
    uc=re.findall(r'RSP-UC-\d+',owners)
    cmp=re.findall(r'RSP-CMP-\d+',owners)
    assert cid not in table and req in add_req and parent in c and c[parent]['milestone']=='M3'
    assert test in add_test and cid in tests[test]['description']
    assert {('addresses',x) for x in uc}|{('allocated_to',x) for x in cmp}|{('derives_from',parent)}=={(e['type'],e['target']) for e in reqs[req]['relationships']}
    assert tests[test]['relationships']==[{'type':'verifies','target':req}]
    assert tests[test]['relationships']==c[test]['relationships'] and reqs[req]['relationships']==c[req]['relationships']
    fixture, expected = oracle.split(' **Expected:** ')
    assert tests[test]['steps']==[fixture] and tests[test]['expected']==[expected], (cid, test)
    assert b[req]['status']==b[test]['status']=='draft'
    for dec in re.findall(r'D(\d{2})',origin): assert 1<=int(dec)<=53
    table[cid]=(req,test)
assert set(table)=={f'R2-{i:02}' for i in range(1,47)}
assert {v[0] for v in table.values()}==add_req and {v[1] for v in table.values()}==add_test
assert not set(rows)&set(table)
parents={k:[e['target'] for e in v.get('relationships',[]) if e['type']=='derives_from'] for k,v in b.items() if v['type']=='requirement'}
from graphlib import TopologicalSorter
assert len(tuple(TopologicalSorter(parents).static_order()))==len(parents)
print('All 53 decisions in order; decision register byte-identical to fourth-reviewed register. All 46 refinement rows verified against exact parent, use case, owner, case and criterion. Derives_from DAG verified.')
print('Total criterion identity count:',len(rows)+len(table))
print('New-case methods:',Counter(tests[k]['method'] for k in add_test))
print('M2 → revised files:',len(git('diff','--name-only','v0.2.0','HEAD').splitlines()))
r2_path='docs/verification/m3-second-correction-criteria.md'
def r2_rows(contents):
    return {line.split('|')[1].strip(): line for line in contents.splitlines() if line.startswith('| R2-')}
before=r2_rows(git('show',f'58fbf01:{r2_path}'))
after=r2_rows((repo/r2_path).read_text())
assert before.keys()==after.keys()
modified=[key for key in after if before[key]!=after[key]]
assert modified==['R2-19','R2-28','R2-44']
assert set(modified)=={key for key,(_,test) in table.items() if c[test]!=b[test]}
assert changed_since_fourth=={'RSP-TST-067','RSP-TST-094','RSP-TST-103','RSP-TST-119'}
assert all(record.get('relationships', []) == c[key].get('relationships', []) for key,record in b.items())
assert new['graph']['incoming']==second['graph']['incoming']
assert b['RSP-TST-067']['method']=='manual'
assert all(criterion not in ' '.join(b['RSP-TST-067']['expected']) for criterion in ('CI-03','QA-01'))
assert all(criterion in ' '.join(b['RSP-TST-067']['steps']) for criterion in ('CI-03','QA-01','BASE-04/05'))
assert git('rev-parse','HEAD','HEAD^{tree}','HEAD^','v0.2.0^{tree}').splitlines()==[
    'f923f8579c185fb8707a454774b288882520c8c9','ea4259a2556dad71f1e9546dbba83b2cf0c5bc66',
    '58fbf01004027c4e67a869c969200481729d951f','20130531896c00fc6a56fb0d85d5b87fa0fa315e']
assert new['sources'][0]['commit']==git('rev-parse','HEAD').strip()
assert len(git('diff','--name-only','58fbf01','HEAD').splitlines())==10
assert git('rev-list','--count','58fbf01..HEAD').strip()=='1'
print('All engineering IDs, relationships, reverse joins and lifecycle states unchanged from fourth review.')
print('Modified criterion and matching YAML cases:', ', '.join(modified))
print('Fourth → candidate files:',len(git('diff','--name-only','58fbf01','HEAD').splitlines()),'commits:',git('rev-list','--count','58fbf01..HEAD').strip())
assert all(path.startswith(('docs/','tests/acceptance/m3.yaml')) for path in git('diff','--name-only','v0.2.0','HEAD').splitlines())
