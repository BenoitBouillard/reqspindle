"""Generate and validate the planning trace from the approved, unchanged source."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

from observation_registry import expand
import yaml

REPO = Path(__file__).resolve().parents[4]
PLAN = Path(__file__).resolve().parents[1]
VERIFICATION = REPO / 'docs/verification'
MATRIX = VERIFICATION / 'm3-acceptance-matrix.md'
ATOMIC = VERIFICATION / 'm3-second-correction-criteria.md'
PREFIX = re.compile(r'^\| ((?:[A-Z]+-A?|R2-)\d\d) \|')
MANUAL = {'BASE-03', 'BASE-04', 'BASE-05', 'BASE-06', 'R2-46'}
FAULT = {'BLD-A03','BLD-A05','BLD-A06','BLD-A07','FS-01','FS-02','FS-03','FS-04',
         'NI-02','NI-04','UI-02','UI-03','QA-04','QA-06','CT-04','WS-08','WS-09',
         'R2-01','R2-04','R2-05','R2-06','R2-07','R2-08','R2-13','R2-39'}

def rows(path):
    for line, text in enumerate(path.read_text().splitlines(), 1):
        m = PREFIX.match(text)
        if m:
            yield m[1], line, [field.strip() for field in text.strip('|').split('|')]

def pointers(term, prefix):
    return {'RSP-'+prefix+'-'+v for v in re.findall(r'(?<![A-Za-z0-9])\d{3}(?![A-Za-z0-9])', term)}

def trace_requirements(text):
    result = set()
    for block in re.findall(r'REQ-[\d/–-]+', text):
        block = block[4:].rstrip('/')
        for token in block.split('/'):
            if '–' in token:
                lower, upper = [int(x) for x in token.split('–')]
                result.update(f'RSP-REQ-{i:03d}' for i in range(lower, upper+1))
            elif token:
                result.add(f'RSP-REQ-{int(token):03d}')
    return result

def locator(path, line):
    return f'{path.relative_to(REPO).as_posix()}:{line}'

def profile(cid):
    stem = cid.split('-')[0]
    if cid.startswith('R2-'):
        i = int(cid[3:])
        if i in (6,7): return 'WP03','filesystem_fault'
        if i in (8,9,11,12,13): return 'WP04','renderer_security'
        if i == 10: return 'WP09','ci_rehearsal'
        if i >= 45: return 'WP10','manual_governance' if i == 46 else 'installed_wheel'
        if i >= 34: return 'WP08','browser_exchange'
        if i == 17: return 'WP07','browser_storage'
        if i in (14,15,20,21,29,30): return 'WP05','static_browser'
        if i >= 16: return 'WP06','interactive_browser'
        return 'WP02','installed_wheel'
    if cid in MANUAL:
        return 'WP10', {'BASE-03':'manual_dependencies','BASE-04':'manual_accessibility',
                        'BASE-05':'manual_publication','BASE-06':'manual_governance'}[cid]
    if stem == 'CFG' or stem == 'BLD' or stem == 'NI':
        return 'WP02','installed_wheel'
    if stem == 'FS': return 'WP03','filesystem_fault'
    if stem == 'DET': return ('WP01','canonical_vectors') if cid == 'DET-02' else ('WP04','cross_platform_bytes')
    if stem == 'SEC': return ('WP09','ci_rehearsal') if cid == 'SEC-07' else ('WP04','renderer_security')
    if stem == 'CI': return 'WP09','ci_rehearsal'
    if stem == 'QA':
        return 'WP10', {'QA-01':'axe','QA-02':'browser_device','QA-03':'performance','QA-04':'performance_fault',
            'QA-05':'browser_exchange','QA-06':'browser_storage','QA-07':'evidence_gate'}[cid]
    if stem == 'WS': return ('WP08','browser_exchange') if cid in {'WS-04','WS-07','WS-10'} else ('WP07','browser_storage')
    if stem in {'CT','FB'}: return ('WP01','canonical_vectors') if cid == 'CT-06' else ('WP08','browser_exchange')
    if stem == 'UI': return ('WP05','static_browser') if cid in {'UI-01','UI-02','UI-03'} else ('WP06','interactive_browser')
    if stem == 'ST': return 'WP05','static_browser'
    return {'BASE-01':('WP05','static_browser'),'BASE-02':('WP09','installed_wheel'),
            'BASE-07':('WP10','installed_wheel'),'BASE-08':('WP08','browser_exchange')}[cid]

def approved_yaml(path):
    return yaml.safe_load(path.read_text())['artifacts']

def main():
    requirements = {
        x['id']: x for p in (REPO/'docs/requirements').glob('*.yaml') for x in approved_yaml(p)
        if x.get('milestone') == 'M3' or x['id'] in {f'RSP-REQ-{i:03d}' for i in range(16,24)}
    }
    tests = {x['id']: x for x in approved_yaml(REPO/'tests/acceptance/m3.yaml')}
    assert len(requirements)==93 and all(x['status']=='approved' for x in requirements.values())
    assert len(tests)==88 and all(x['status']=='approved' for x in tests.values())
    refs = defaultdict(set)
    for test, data in tests.items():
        for expected in data['expected']:
            for c in re.findall(r'\b(?:[A-Z]+-A?\d{2}|R2-\d{2})\b',expected):
                refs[c].add(test)
    raw = {}
    supplement = {}
    for c, line, fields in rows(MATRIX):
        if fields[1].startswith('['):
            path = re.search(r'\]\(([^)]+)\)', fields[1])[1]
            raw[c] = (line, (VERIFICATION/path).resolve(), fields)
        else:
            supplement[c] = (line, fields)
    mapping = {}
    for c, (line, path, index) in raw.items():
        pos, fields = next((p,f) for row,p,f in rows(path) if row==c and (path!=MATRIX or not f[1].startswith('[')))
        if len(fields)>=4 and (c.startswith('CFG-') or c.startswith('ST-') or c.startswith('BLD-')):
            fixture, expected = fields[1:3]
        else:
            fixture = expected = fields[2] if c.startswith('BASE-') else fields[1]
        cases = pointers(index[2], 'TST') | refs[c]
        case_reqs = {e['target'] for t in cases for e in tests[t]['relationships'] if e['type']=='verifies'}
        mapping[c] = {'fixture_recipe':fixture,'independent_oracle':expected,
                      'normative_oracle':locator(path,pos),'criterion_index':locator(MATRIX,line),
                      'cases':sorted(cases),'requirements':sorted(trace_requirements(index[3])|case_reqs)}
    for c, line, f in rows(ATOMIC):
        case = f[4]
        text = f[5]
        mapping[c] = {'fixture_recipe':text.split('**Expected:',1)[0].strip(),
                      'independent_oracle':text.split('**Expected:',1)[-1].lstrip('* ').strip(),
                      'normative_oracle':locator(ATOMIC,line),'criterion_index':locator(ATOMIC,line),
                      'cases':sorted({case}|refs[c]),'requirements':sorted(pointers(f[2],'REQ'))}
    assert len(mapping)==140
    assert {t for v in mapping.values() for t in v['cases']}==tests.keys()
    assert {r for v in mapping.values() for r in v['requirements']}==requirements.keys()
    work = json.loads((PLAN/'work-packages.json').read_text())
    complete = set()
    while len(complete)<len(work):
        eligible = {k for k,v in work.items() if k not in complete and set(v['after']) <= complete}
        assert eligible, 'missing or cyclic predecessor'
        complete.update(eligible)
    assert {c for w in work.values() for c in w['components']}=={
        f'CMP-{i:03d}' for i in (1,2,3,4,7,8,9,10)}
    assert {i for w in work.values() for i in w['interfaces']}=={f'IFC-{i:03d}' for i in range(1,6)}
    for c, entry in mapping.items():
        owner, method=profile(c)
        assert owner in work
        entry.update(work_package=owner, method=method, verification_level='acceptance',
            mode='manual' if c in MANUAL else 'automated', environment_profile=method,
            evidence_path=f'acceptance/<candidate>/<environment>/{c}/<subcase>/<observation>.json',
            completion='All applicable observations satisfy the approved independent oracle with recorded actual evidence.',
            fault_injection='Inject each failure named by the approved recipe separately.' if c in FAULT else None,
            status='NOT_RUN')
    decisions = {}
    for line in (VERIFICATION/'m3-traceability.md').read_text().splitlines():
        if re.match(r'^\| M3-D\d\d \|',line):
            d, req, case, *_= [f.strip() for f in line.strip('|').split('|')]
            decisions[d]=sorted(c for c,v in mapping.items() if case in v['cases'] and req in v['requirements'])
    for line in MATRIX.read_text().splitlines():
        if re.match(r'^\| M3-D\d\d \|',line):
            d, cr = [f.strip() for f in line.strip('|').split('|')]
            selected=set()
            for group in cr.split(';'):
                first, *rest=group.strip().split('/')
                if '–' in first:
                    hit=re.fullmatch(r'(.+?)(\d\d)–(\d\d)',first)
                    selected.update(f'{hit[1]}{i:02d}' for i in range(int(hit[2]),int(hit[3])+1))
                else:
                    selected.add(first)
                    selected.update(first[:-2]+v for v in rest)
            decisions[d]=sorted(selected)
    assert len(decisions)==53 and all(ids and set(ids)<=mapping.keys() for ids in decisions.values())
    observations=expand(mapping)
    for c, group in observations.items():
        mapping[c]['observation_ids']=[row['id'] for row in group]
        mapping[c]['observation_plan']={'registry':'observation-registry.json','group':c}
    observation_path=PLAN/'observation-registry.json'
    # Store immutable group defaults once. Per-observation overrides are explicit.
    shared=('fixture','fixture_class','fixture_source','preconditions','normative_input',
            'work_package','method','environment','status')
    rendered=[]
    for c, group in sorted(observations.items()):
        defaults={key:group[0][key] for key in shared}
        stored_rows=[{key:value for key,value in row.items() if key not in defaults or defaults[key]!=value}
              for row in group]
        assert [defaults | row for row in stored_rows] == group
        render=lambda value: json.dumps(value,ensure_ascii=False,sort_keys=True)
        formatted_rows=',\n'.join('    '+render(row) for row in stored_rows)
        rendered.append(f'  "{c}": {{\n    "defaults": {render(defaults)},\n    "observations": [\n'
                        +formatted_rows+'\n    ]\n  }')
    observation_serialized='{\n'+',\n'.join(rendered)+'\n}\n'
    if '--write' in sys.argv:
        observation_path.write_text(observation_serialized)
    else:
        assert observation_path.read_text()==observation_serialized
    known={row['id'] for group in observations.values() for row in group}
    assert len(known)==sum(len(group) for group in observations.values())
    result={'criteria':mapping,
         'by_requirement':{r:sorted(c for c,v in mapping.items() if r in v['requirements']) for r in requirements},
         'by_case':{t:sorted(c for c,v in mapping.items() if t in v['cases']) for t in tests},
         'by_decision':decisions,
         'by_work_package':{w:sorted(c for c,v in mapping.items() if w==v['work_package']) for w in work}}
    dest=PLAN/'criterion-plan.json'
    serialized=json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
    if '--write' in sys.argv:
        dest.write_text(serialized)
    else:
        assert dest.read_text()==serialized
    print(f'{len(known)} uniquely addressed proposed observations, all runtime observations NOT_RUN')
    print('93 approved requirements; 88 approved cases; 140 criteria; 53 decisions; 8 components; 5 interfaces; 10 acyclic work packages')

if __name__ == '__main__':
    main()
