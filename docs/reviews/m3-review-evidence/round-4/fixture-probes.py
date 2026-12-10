"""Probe the released M2 inputs behind R2-28, R2-39 and R2-45B.

Invoke with the installed M2 environment's Python, passing its CLI path,
the exact clean candidate Git clone, and a writable evidence directory.
The temporary clone stays uncommitted; probe writes never touch the candidate.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import yaml
from reqspindle.schema import VERSIONED_SCHEMAS, validator

cli, candidate, evidence = (Path(arg).resolve() for arg in sys.argv[1:])
artifact_schema = validator(VERSIONED_SCHEMAS['artifacts', '0.1'])
report_schema = validator(VERSIONED_SCHEMAS['report', '0.2'])
RULE = 'APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE'
IDENTITY = {'rule': RULE, 'artifact': 'EX-REQ-001',
            'relationship': {'type': 'addresses', 'target': 'EX-UC-001'}}


def artifact(id_, type_, title, status='draft', **fields):
    return {'id': id_, 'type': type_, 'title': title,
            'description': 'Synthetic review fixture.', 'status': status, **fields}


def edge(kind, target):
    return {'type': kind, 'target': target}


with tempfile.TemporaryDirectory(prefix='m3-review-fixture-') as tmp:
    root = Path(tmp) / 'probe'
    subprocess.run(['git', 'clone', '--quiet', '--no-local', candidate, root], check=True)

    def put_config(value):
        (root / 'reqspindle.yaml').write_text(yaml.safe_dump(value), encoding='utf-8')

    def validate(name, records, policies=None, malformed=False):
        config = {'config_version': '0.2', 'project': 'Review fixture',
                  'sources': [{'key': 'example', 'path': '.', 'namespaces': ['EX'],
                               'include': ['docs/actors/actors.yaml']}]}
        if policies:
            config['policies'] = policies
        if malformed:
            config.pop('project')
        put_config(config)
        bundle = {'schema_version': '0.1', 'artifacts': records}
        artifact_schema.validate(bundle)
        (root / 'docs/actors/actors.yaml').write_text(
            yaml.safe_dump(bundle), encoding='utf-8')
        process = subprocess.run([cli, 'validate', '--project', root, '--format', 'json'],
                                 capture_output=True, check=False)
        doc = json.loads(process.stdout)
        report_schema.validate(doc)
        (evidence / f'{name}.json').write_bytes(process.stdout)
        print(name, process.returncode, doc['status'],
              [d['code'] for d in doc['diagnostics']])
        return process.returncode, doc

    req = artifact('EX-REQ-001', 'requirement', 'Synthetic requirement')
    test = artifact('EX-TST-001', 'test_case', 'Synthetic test', method='manual',
                    level='acceptance', steps=['Observe authored record.'],
                    expected=['Authored record is available.'],
                    relationships=[edge('verifies', 'EX-REQ-001')])
    exe = artifact('EX-EXE-001', 'test_execution', 'Synthetic execution',
                   outcome='pass', executed_at='2026-01-01T00:00:00Z',
                   configuration={'software': [{'key': 'example', 'commit': '1' * 40}]},
                   test_definition_commit='2' * 40, evidence='https://example.invalid/evidence/1',
                   relationships=[edge('executes', 'EX-TST-001')])
    code, execution = validate('fixture-r2-45-execution', [req, test, exe])
    assert code == 0
    graph = execution['graph']
    entries = graph['artifacts']
    assert [entry['record'] for entry in entries if entry['record']['type']=='test_execution'] == [exe]
    for target, source in [('EX-TST-001', 'EX-EXE-001'), ('EX-REQ-001', 'EX-TST-001')]:
        assert {'source': source, 'edge_index': 0} in graph['incoming'][target]
    print('Exact R2-45B authored execution and both reverse joins verified.')

    req = req | {'status': 'approved', 'relationships': [edge('addresses','EX-UC-001')]}
    uc = artifact('EX-UC-001', 'use_case', 'Synthetic use case')
    for scenario, records, setting, count in [
        ('violation', [req,uc], 'warning', 'violated'),
        ('off', [req,uc], 'off', 'disabled'),
        ('changed-lifecycle', [req | {'status':'draft'},uc], 'off', 'not_applicable'),
        ('passed-same-applicability', [req,uc | {'status':'approved'}], 'warning', 'passed'),
        ('candidate-absent', [uc], 'warning', None),
    ]:
        code, result = validate(f'fixture-r2-39-{scenario}', records,
                                {RULE: {'severity': setting}})
        assert code == 0 and result['diagnostics_complete'] and result['integrity']=='valid'
        present = [d for d in result['diagnostics'] if d.get('identity')==IDENTITY]
        assert bool(present)==(scenario=='violation')
        row = next(p for p in result['policy_results'] if p['rule']==RULE)
        if count:
            assert row['summary'][count]==1
        else:
            assert sum(row['summary'].values())==0
        print('  released policy count check:', count, row['summary'])
    code, invalid = validate('fixture-r2-28-configuration', [uc], malformed=True)
    assert code==1 and invalid['graph'] is None
    d3=invalid['diagnostics'][0]
    assert d3['code']=='CONFIG_INVALID' and d3['artifact_id'] is None and 'outcome' not in d3
    rules = {r['code']:r for r in json.loads(
        subprocess.check_output([cli,'rules','--format','json']))['rules']}
    assert rules['CONFIG_INVALID']['category']=='integrity' and rules[RULE]['category']=='lifecycle'
    print('R2-28 released categories verified; CONFIG_INVALID has no policy outcome field.')
