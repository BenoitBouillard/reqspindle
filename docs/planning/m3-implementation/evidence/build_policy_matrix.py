"""Round-two planning oracle for the approved BLD-02/04 decision tables."""
from copy import deepcopy
import csv
from itertools import product
import json
from pathlib import Path
import sys

from disclosure_probe import load
from semantic_contracts import build, schema

FIXTURE = Path(__file__).resolve().parents[1] / 'fixtures' / 'build-policy-matrix.tsv'
POLICIES = ('validated', 'integrity_valid', 'diagnostic_allowed')
CLEANLINESS = ('clean', 'dirty', 'unknown')
FLAGS = (False, True)

# Ordered as POLICIES. These are BLD-02 pre-cleanliness eligibility cells.
LANES = {
    'valid':      ('success', 0, 'valid', 'compliant', True, 'engineering', (True, True, True)),
    'warning':    ('success', 0, 'valid', 'non_compliant', True, 'engineering', (True, True, True)),
    'waived':     ('success', 0, 'valid', 'compliant_with_waivers', True, 'engineering', (True, True, True)),
    'blocking':   ('invalid', 1, 'valid', 'non_compliant', True, 'engineering', (False, True, True)),
    'structural': ('invalid', 1, 'invalid', 'not_evaluated', False, 'diagnostic_only', (False, False, True)),
    'unsafe':     ('invalid', 1, 'not_evaluated', 'not_evaluated', False, 'diagnostic_only', (False, False, True)),
    'd52':        ('invalid', 1, 'not_evaluated', 'not_evaluated', False, 'diagnostic_only', (False, False, True)),
    'denied':     ('not_run', None, None, None, None, None, (False, False, False)),
    'common':     ('invalid', 1, 'not_evaluated', 'not_evaluated', False, None, (False, False, False)),
}
FAIL_POLICY = dict(zip(POLICIES, ('VALIDATION_NOT_SUCCESS','INTEGRITY_NOT_VALID','MODE_NOT_ALLOWED'),strict=True))
FAIL_CLEAN = {'dirty':'CLEAN_REQUIRED_DIRTY','unknown':'CLEAN_REQUIRED_UNKNOWN'}


def cases():
    for lane,(validation,validation_exit,integrity,compliance,complete,mode,table) in LANES.items():
        cleanliness = ('unknown',) if lane in ('d52','denied','common') else CLEANLINESS
        dispositions = ('activated', 'staging-failed') if mode else (lane,)
        policies = (None,) if lane=='common' else POLICIES
        clean_flags = (None,) if lane=='common' else FLAGS
        for clean, disposition, policy, require_clean, gate in product(
                cleanliness, dispositions, policies, clean_flags, FLAGS):
            reasons = []
            if disposition!='activated':
                reasons += ['BUILD_FAILURE','NO_VERIFIED_ACTIVATION']
                if policy is None:
                    reasons.append('POLICY_NOT_ESTABLISHED')
                status, code = 'failure', 2
            else:
                if not table[POLICIES.index(policy)]:
                    reasons.append(FAIL_POLICY[policy])
                if require_clean and clean!='clean':
                    reasons.append(FAIL_CLEAN[clean])
                status, code = ('gate_rejected',1) if gate and reasons else ('success',0)
            case_id = f'{lane}-{clean}-{disposition}-{policy or "unset"}-{require_clean}-{gate}'.lower()
            yield dict(id=case_id,lane=lane,cleanliness=clean,disposition=disposition,policy=policy,
                       require_clean=require_clean,gate_requested=gate,validation_status=validation,
                       validation_exit=validation_exit,integrity=integrity,policy_compliance=compliance,
                       evaluation_complete=complete,qualified_mode=mode,
                       generation_mode=mode if disposition=='activated' else None,
                       active_generation_verified=disposition=='activated',
                       expected_status=status,expected_exit=code,eligible=not reasons,reasons=json.dumps(sorted(reasons),separators=(',',':')))


def wire(value):
    if value is None:
        return 'null'
    return str(value).lower() if isinstance(value,bool) else str(value)


def envelope(case, fixture):
    """Populate controlled planning facts at the evaluator/staging seam."""
    out=deepcopy(fixture)
    lane=case['lane']
    active=case['active_generation_verified']
    complete=case['evaluation_complete']
    mode=case['qualified_mode']
    stage=out['stages']
    stage.update(engineering_configuration='rejected' if lane=='d52' else 'completed',
                 evaluation='completed' if lane not in ('d52','denied','common') else 'not_run',
                 restitution='not_run' if lane=='denied' else 'completed',
                 resources='completed' if complete else 'not_run',
                 destination_authorization='rejected' if lane=='denied' else 'completed',
                 staging='completed' if active else 'failed' if mode else 'not_run',
                 activation='completed' if active else 'not_run')
    if lane=='common':
        stage.update(configuration='rejected',portal_options='not_run',engineering_configuration='not_run',
                     destination_authorization='not_run')
        out['settings']=None
        out['provenance']['project_id']=None
    else:
        out['settings']['publication.policy']['value']=case['policy']
        out['settings']['publication.require_clean']['value']=case['require_clean']
    out['provenance']['cleanliness']=case['cleanliness']
    if complete:
        out['provenance']['project']='Policy matrix fixture'
    out['validation'].update(status=case['validation_status'],exit_code=case['validation_exit'],
                             integrity=case['integrity'],policy_compliance=case['policy_compliance'],
                             evaluation_complete=complete,graph_available=None if lane=='denied' else complete)
    if lane=='denied':
        out['validation'].update(summary=None,restitution=None)
        out['diagnostics']['engineering']=None
    if not active:
        out['generation']=dict(status='failed' if mode else 'not_run',mode=None,
                               content_fingerprint=None,manifest_digest=None)
        out['destination']=dict(state='unchanged',active_generation_verified=False)
    else:
        out['generation']['mode']=case['generation_mode']
    out.update(status=case['expected_status'],exit_code=case['expected_exit'])
    out['publication']=dict(policy=case['policy'],require_clean=case['require_clean'],
                            gate_requested=case['gate_requested'],eligible=case['eligible'],
                            reasons=json.loads(case['reasons']))
    return out


def main():
    matrix=list(cases())
    assert len(matrix)==470 and len({r['id'] for r in matrix})==len(matrix)
    if '--write' in sys.argv:
        with FIXTURE.open('w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(matrix[0]),delimiter='\t',lineterminator='\n')
            writer.writeheader()
            writer.writerows({k:wire(v) for k,v in case.items()} for case in matrix)
    with FIXTURE.open(newline='',encoding='utf-8') as stream:
        assert list(csv.DictReader(stream,delimiter='\t'))==[
            {k:wire(v) for k,v in row.items()} for row in matrix]
    fixture=load('build-result-0.1.valid.json')
    for row in matrix:
        result=envelope(row,fixture)
        schema('build-result-0.1',result)
        build(result)
    print(f'{len(matrix)} deterministic policy/cleanliness/activation/gate rows matched BLD-02 and BLD-04')
    print('D52 only permits unknown cleanliness; denied destination/common configuration lanes never reach activation')


if __name__=='__main__':
    main()
