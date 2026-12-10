"""Bind independent planning expectations to exact acceptance evidence addresses."""
import csv
import json
from pathlib import Path
import sys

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
            group.append(record('main',f'o{i:02}',spec['procedure'],expected.strip()))
        if key in {'BASE-04','QA-02'}:
            for environment in ('AT-W','AT-M','AT-I','AT-A'):
                modes=('keyboard','screen-reader') if environment in ('AT-W','AT-M') else ('touch','screen-reader')
                for mode in modes:
                    for case in rows('manual-observations.tsv'):
                        subcase=f'{environment}-{mode}'
                        row=record(subcase,case['id'],case['operation'],case['expected'])
                        row['environment']=environment
                        row['method']='manual '+mode+'; WCAG '+case['wcag']
                        group.append(row)
        if key in {'FS-03','R2-07'}:
            for case in rows('recovery-cases.tsv'):
                if key=='R2-07' and case['id'] not in {'FS-J03','FS-J05','FS-J08'}:
                    continue
                op=case['phase']+' | '+case['precondition']+' | '+case['injection']
                for field in ('expected_active','expected_journal','expected_association','exit','eligible'):
                    group.append(record(case['id'],field,op,case[field]))
        if key in {'QA-03','QA-04','QA-05','SEC-04','CFG-A09'}:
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
        if key in {'BLD-A04','ST-A08','CI-01'}:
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
            if key in ('R2-41','R2-42'):
                for case in data['projection_cases']:
                    p=case['projection']
                    op='Apply canonical disclosure selection '+case['id']+' against pinned original.'
                    subcase=p['projection_id'][-3:]
                    group.append(record(subcase,'sha256',op,p['projection_fingerprint']))
                    group.append(record(subcase,'projection-id',op,'Repeat reuses exact specimen ID after initial fixture allocation: '+p['projection_id']))
                    for field,label in p['omissions'].items():
                        group.append(record(subcase,field,op,'Omission label '+label+
                                            ('; value equals fixture exactly' if label=='disclosed' else '; value absent in all seven output surfaces')))
            else:
                for seq in data['sequences']:
                    for i,(op,expected) in enumerate(zip(seq['input'],seq['expected'],strict=True),1):
                        group.append(record(seq['id'],f'step-{i}',op,expected))
        groups[key]=group
    ids=[obs['id'] for group in groups.values() for obs in group]
    assert len(ids)==len(set(ids))
    return groups
