from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import subprocess
import yaml
from reqspindle.schema import VERSIONED_SCHEMAS, validator

base = Path(__file__).resolve().parent
root = base.parent / 'm3'
load = lambda name: json.loads((base / name).read_bytes())
r, old, rules, policies = map(load, ('m3-validation.json', 'm2-validation.json', 'rules.json', 'policies.json'))
for kind, version, data in [('report','0.2',r), ('report','0.2',old), ('rules','0.1',rules), ('policies','0.1',policies)]:
    validator(VERSIONED_SCHEMAS[kind, version]).validate(data)
assert len(rules['rules']) == 43
assert r['project'] == policies['project']
assert r['effective_policies'] == old['effective_policies'] == policies['effective_policies']
assert r['waivers'] == old['waivers'] == policies['waivers'] == []
assert r['diagnostics'] == old['diagnostics']
assert all(d['severity'] == 'warning' and d['outcome'] == 'violated' and d['details_complete'] for d in r['diagnostics'])
for data in [r, old]:
    assert data['tool_version'] == '0.2.0'
    assert data['status'] == 'success' and data['evaluation_complete'] and data['diagnostics_complete']
    assert data['integrity'] == 'valid' and data['policy_compliance'] == 'non_compliant'
    assert len(data['policy_results']) == 15
    groups = {p['rule']: p for p in data['policy_results']}
    for p in groups.values():
        assert sum(p['violations_by_severity'].values()) == p['summary']['violated']
    outcome_by_rule = Counter((d['code'], d['severity']) for d in data['diagnostics'])
    assert outcome_by_rule == Counter({(p['rule'], s): c for p in groups.values() for s,c in p['violations_by_severity'].items() if c})
    assert data['diagnostic_counts'] == {'detected':57,'exported':57,'omitted':0}
def collect(data):
    entries = data['graph']['artifacts']
    records = {e['record']['id']: e['record'] for e in entries}
    assert len(records) == len(entries) == data['summary']['artifacts']
    return records
now, before = collect(r), collect(old)
assert {i for i in before if now[i] != before[i]} == {'RSP-REQ-017','RSP-REQ-018'}
schema = validator(VERSIONED_SCHEMAS['artifacts','0.1'])
catalogue = defaultdict(set)
for e in r['graph']['artifacts']:
    catalogue[e['location']['path']].add(e['record']['id'])
ids = []
for path, expected in catalogue.items():
    source = (root / path).read_text(encoding='utf-8')
    content = source.split('---', 2)[1] if path.endswith('.md') else source
    bundle = yaml.safe_load(content)
    schema.validate(bundle)
    found = [record['id'] for record in bundle['artifacts']]
    assert set(found) == expected
    ids.extend(found)
assert len(ids) == len(set(ids)) == len(now)
endpoint_types = {}
for line in (root / 'docs/architecture/traceability.md').read_text().splitlines():
    match = re.match(r'^\| `(\w+)` \| ([^|]+) \| ([^|]+) \|', line)
    if match:
        name, sources, targets = match.groups()
        endpoint_types[name] = tuple(set(re.findall(r'`(\w+)`', v)) for v in (sources, targets))
assert len(endpoint_types) == 9
incoming = defaultdict(set)
verifies = defaultdict(set)
for source, record in now.items():
    outgoing = [(e['type'],e['target']) for e in record.get('relationships', [])]
    assert len(set(outgoing)) == len(outgoing)
    for index,(kind,target) in enumerate(outgoing):
        types = endpoint_types[kind]
        assert source != target and record['type'] in types[0] and now[target]['type'] in types[1]
        incoming[target].add((source,index))
        if kind == 'verifies':
            verifies[target].add(source)
    if record['type'] == 'test_case':
        assert any(k == 'verifies' for k,t in outgoing)
    if record['type'] == 'test_execution':
        assert sum(k == 'executes' for k,t in outgoing) == 1
assert set(r['graph']['incoming']) == set(now)
for target, refs in r['graph']['incoming'].items():
    assert len(refs) == len(incoming[target])
    assert incoming[target] == {(x['source'], x['edge_index']) for x in refs}
m3_reqs = {i for i,rec in now.items() if rec['type'] == 'requirement' and rec.get('milestone') == 'M3'}
assert m3_reqs == {f'RSP-REQ-{i:03d}' for i in list(range(16,24))+list(range(65,104))}
m3_tests = {i for i,rec in now.items() if rec['type'] == 'test_case' and rec.get('milestone') == 'M3'}
assert m3_tests == {f'RSP-TST-{i:03d}' for i in range(34,73)}
assert all(verifies[i] & m3_tests for i in m3_reqs)
assert all(now[i]['status'] == 'draft' for i in m3_reqs | m3_tests)
for i in range(39):
    assert f'RSP-TST-{34+i:03d}' in verifies[f'RSP-REQ-{65+i:03d}']
protected = subprocess.run(['git','diff','--exit-code','v0.2.0','HEAD','--','src','schemas','.github','pyproject.toml','setup.py','MANIFEST.in','tests/m2','tests/unit','tests/integration','tests/acceptance/m1.yaml','tests/acceptance/m2.yaml','scripts','reqspindle.yaml','AGENTS.md'],cwd=root)
assert protected.returncode == 0
print(f'{len(now)} unique records in {len(catalogue)} schema-valid input bundles; {sum(map(len,incoming.values()))} typed edges and reverse joins')
print(f'{len(m3_reqs)} draft M3 requirements, {len(m3_tests)} draft M3 test cases, {sum(len(verifies[i]&m3_tests) for i in m3_reqs)} typed M3 verification links')
print('Released records differ only at draft REQ-017 and REQ-018; 57 diagnostics unchanged; four installed output schema checks passed and protected path diff empty.')
