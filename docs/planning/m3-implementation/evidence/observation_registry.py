"""Bind independent planning expectations to exact acceptance evidence addresses."""
import csv
import json
from pathlib import Path
import hashlib
import re

PLAN=Path(__file__).resolve().parents[1]
FIXTURES=PLAN/'fixtures'

def rows(name):
    with (FIXTURES/name).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream,delimiter='\t'))

def expand(criteria):
    catalogue=json.loads((FIXTURES/'fixture-catalogue.json').read_bytes())
    specifications=rows('observation-oracles.tsv')
    assert len(specifications)==len({r['criterion'] for r in specifications})==len(criteria)
    assert {r['criterion'] for r in specifications}==criteria.keys()
    for fixture in catalogue.values():
        assert (PLAN/fixture['source']).is_file()
    groups={}
    for spec in specifications:
        key=spec['criterion']
        entry=criteria[key]
        fixture=catalogue[spec['fixture']]
        def record(subcase, id_, operation, expected):
            return {'id':f'{key}.{subcase}.{id_}','fixture':spec['fixture'],'fixture_class':fixture['class'],
                    'fixture_source':fixture['source'],'preconditions':fixture['precondition'],
                    'normative_input':entry['normative_oracle'],
                    'operation':operation,'expected':expected,'work_package':entry['work_package'],
                    'method':entry['method'],'environment':entry['environment_profile'],
                    'evidence':f'acceptance/<candidate>/<environment>/{key}/{subcase}/{id_}.json','status':'NOT_RUN'}
        group=[]
        for i,expected in enumerate(spec['observations'].split(';'),1):
            assert expected.strip()
            statement=expected.strip()
            label=re.sub('[^a-z0-9]+','-',statement.lower()).strip('-')[:44].rstrip('-')
            stable=hashlib.sha256(statement.encode()).hexdigest()[:10]
            group.append(record('main',f'{label}-{stable}',spec['procedure'],statement))
        if key in {'BASE-04','QA-02'}:
            cells={'AT-W-Firefox-NVDA':'screen-reader','AT-W-Chrome-NVDA':'screen-reader',
                   'AT-W-Edge-NVDA':'screen-reader','AT-W-Firefox':'keyboard',
                   'AT-W-Chrome':'keyboard','AT-W-Edge':'keyboard','AT-M-Safari':'keyboard',
                   'AT-M-Safari-VoiceOver':'screen-reader','AT-I-Safari-touch':'touch',
                   'AT-I-Safari-VoiceOver':'screen-reader','AT-A-Chrome-touch':'touch',
                   'AT-A-Chrome-TalkBack':'screen-reader','AT-A-Chrome-keyboard':'keyboard'}
            for cell,mode in cells.items():
                for case in rows('manual-observations.tsv'):
                    if mode=='touch' and case['id'] in {'K06','K08','K09','K11','K14','K19'}:
                        continue
                    operation=case['operation']
                    if mode=='touch':
                        operation='Use touch taps/swipes without a keyboard. '+operation
                    row=record(cell,case['id'],operation,case['expected'])
                    row['environment']=cell
                    row['method']='manual '+mode+'; WCAG '+case['wcag']
                    group.append(row)
        if key in {'FS-03','R2-07'}:
            for case in rows('recovery-cases.tsv'):
                if key=='R2-07' and case['id'] not in {'FS-J03','FS-J05','FS-J08'}:
                    continue
                op=case['phase']+' | '+case['precondition']+' | '+case['injection']
                for field in ('expected_active','expected_journal','expected_association','exit','eligible'):
                    group.append(record(case['id'],field,op,case[field]))
        if key in {'QA-04','QA-05','SEC-04','CFG-A09'}:
            for case in rows('boundary-cases.tsv'):
                i=int(case['id'][1:])
                if key=='QA-05' and i not in {*range(33,50),53,54}:
                    continue
                if key=='QA-04' and not 12<=i<=32:
                    continue
                if key=='SEC-04' and not 1<=i<=11:
                    continue
                if key=='CFG-A09' and i not in (51,52):
                    continue
                group.append(record(case['id'],'exact',case['exact_recipe'],
                                    'Accept measure '+case['measure']+' at '+case['maximum']+' when independently valid.'))
                group.append(record(case['id'],'over',case['plus_one_recipe'],case['expected_overage']))
        if key=='BLD-A04':
            for case in rows('build-policy-matrix.tsv'):
                facts = (f"Seed {case['lane']} at the evaluator/staging seam with "
                         f"cleanliness={case['cleanliness']}, disposition={case['disposition']}, "
                         f"policy={case['policy']}, require_clean={case['require_clean']}, "
                         f"gate_requested={case['gate_requested']}.")
                outcome = {k:case[k] for k in ('validation_status','validation_exit','integrity',
                           'policy_compliance','evaluation_complete','generation_mode',
                           'active_generation_verified','expected_status','expected_exit','eligible')}
                for field,value in outcome.items():
                    try:
                        outcome[field]=json.loads(value)
                    except ValueError:
                        pass
                outcome['reasons']=json.loads(case['reasons'])
                row=record(case['id'],'exact-outcome',facts,json.dumps(outcome,sort_keys=True))
                row['fixture_source']='fixtures/build-policy-matrix.tsv'
                group.append(row)
        if key=='BLD-A08':
            for field,values in {'integrity':['invalid','valid','null'], 'policy_compliance':[
                    'compliant','compliant_with_waivers','non_compliant','null']}.items():
                for value in values:
                    group.append(record('d52-rebound',f'{field}-{value}',
                        'Set only '+field+' to '+value+' in the D52 result and linked portal, recompute every byte hash, then deliver.',
                        'D52 semantic rejection, no deploy authorization.'))
        if key in {'QA-07','R2-46'}:
            for name,expected in [('wrong-wheel','NOT_RUN'),('wrong-oracle','NOT_RUN'),
                                  ('conflicting-pass-actuals','ERROR'),('unsubstantiated-pass','FAIL'),
                                  ('damaged-readback','ERROR')]:
                group.append(record('receipt-binding',name,
                    'Replay the round-two '+name+' receipt with all unaffected observations passing.',
                    'Affected observation '+expected+'; mandatory rollup blocked.'))
        if key in {'ST-A08','CI-01'}:
            for case in rows('build-cases.tsv'):
                if key=='ST-A08' and case['id'] not in {'B-D52-CLEAN','B-DIRTY','B-VALID'}:
                    continue
                op='Use fixture row '+case['id']+' with listed validation/status/cleanliness and gate settings.'
                for field in ('expected_exit','eligible','reasons'):
                    group.append(record(case['id'],field,op,case[field]))
        if key=='R2-19':
            facets=json.loads((FIXTURES/'facet-vectors.json').read_bytes())
            letters=facets['order']
            for op in ('or','and'):
                for i,a in enumerate(letters):
                    for j,b in enumerate(letters):
                        group.append(record('operator',f'{op}-{a}-{b}',f'Apply {op.upper()}({a},{b}).',facets[op][i][j]))
            for i,a in enumerate(letters):
                group.append(record('operator',f'not-{a}',f'Apply NOT({a}).',facets['not'][i]))
        if key in {'R2-41','R2-42','R2-43','R2-35','R2-37'}:
            data=json.loads((FIXTURES/'disclosure-cases.json').read_bytes())
            if key=='R2-41':
                for case in data['projection_cases']:
                    p=case['projection']
                    op='Apply canonical disclosure selection '+case['id']+' against pinned original.'
                    subcase=p['projection_id'][-3:]
                    group.append(record(subcase,'sha256',op,p['projection_fingerprint']))
                    group.append(record(subcase,'projection-id',op,'Repeat reuses exact specimen ID after initial fixture allocation: '+p['projection_id']))
                    for field,label in p['omissions'].items():
                        group.append(record(subcase,field,op,'Omission label '+label+
                                            ('; value equals fixture exactly' if label=='disclosed' else '; value absent')))
            elif key=='R2-42':
                for sink in ('preview','json','markdown','filename','metadata','index','preimage'):
                    for field in sorted(data['optional_values']):
                        group.append(record(sink,field,'Produce the minimal projection and inspect '+sink+'.',
                                            'Exact fixture sentinel for '+field+' absent.'))
                for field in ('project-id','annotation-id','revision-id','contributor','annotation-type','target','body'):
                    group.append(record('missing-mandatory',field,'Omit only '+field+'.','Reject export before creating any projection.'))
            else:
                applies={'R2-43':{'response-late-original'},'R2-35':{'delete-default','retain-exact','incoming-tombstone','restore'},
                         'R2-37':{'delete-default','restore'}}[key]
                for seq in data['sequences']:
                    if seq['id'] not in applies:
                        continue
                    for i,(op,expected) in enumerate(zip(seq['input'],seq['expected'],strict=True),1):
                        token=hashlib.sha256(op.encode()).hexdigest()[:10]
                        group.append(record(seq['id'],f'event-{token}',op,expected))
        for case in rows('review-observations.tsv'):
            if case['criterion']==key:
                row=record('review-control',case['id'],case['operation'],case['expected'])
                row['fixture_variant']=case['fixture']
                if case['fixture'] in ('r2-44-feedback','personal-review'):
                    row['fixture_source']='fixtures/r2-44-feedback.json'
                elif case['fixture'].startswith('r2-') or case['fixture']=='large-row':
                    row['fixture_source']='evidence/acceptance_inputs.py'
                group.append(row)
        if key in {'FS-03','R2-07'}:
            for case in rows('recovery-bootstrap.tsv'):
                for field in ('active','anchor','state','exit','eligible'):
                    row=record(case['id'],field,case['action']+' | '+case['premise'],case[field])
                    row['fixture_source']='fixtures/recovery-bootstrap.tsv'
                    group.append(row)
        if key=='QA-03':
            for case in rows('performance-cells.tsv'):
                for measure in ('start','stop','oracle','target'):
                    row=record(case['id'],measure,case['workload'],case[measure])
                    row['fixture_source']='fixtures/performance-cells.tsv'
                    row['environment']=case['cell']
                    group.append(row)
        groups[key]=group
    ids=[obs['id'] for group in groups.values() for obs in group]
    assert len(ids)==len(set(ids))
    return groups
