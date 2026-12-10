"""Planning consistency checks for cross-contract decision and recovery fixtures."""
import csv
from pathlib import Path
from disclosure_probe import load

PLAN=Path(__file__).resolve().parents[1]
def rows(name):
    with (PLAN/'fixtures'/name).open(newline='',encoding='utf-8') as stream:
        return list(csv.DictReader(stream,delimiter='\t'))

def computed_reasons(row):
    active=row['verified_active']=='true'
    failure=row['expected_exit']=='2'
    reasons=set()
    if not active:
        reasons.add('NO_VERIFIED_ACTIVATION')
    if failure:
        reasons.add('BUILD_FAILURE')
    if row['policy']=='null':
        reasons.add('POLICY_NOT_ESTABLISHED')
    elif active:
        if row['policy']=='validated' and row['validation']!='0':
            reasons.add('VALIDATION_NOT_SUCCESS')
        if row['policy']=='integrity_valid' and (row['generation'],row['status_integrity'],row['complete'])!=(
                'engineering','valid','true'):
            reasons.add('INTEGRITY_NOT_VALID')
        if row['policy']=='diagnostic_allowed' and row['generation'] not in ('engineering','diagnostic_only'):
            reasons.add('MODE_NOT_ALLOWED')
        if row['require_clean']=='true' and row['cleanliness']!='clean':
            reasons.add('CLEAN_REQUIRED_'+row['cleanliness'].upper())
    return reasons

build=rows('build-cases.tsv')
recovery=rows('recovery-cases.tsv')
bounds=rows('boundary-cases.tsv')
for table in (build,recovery,bounds):
    assert all(None not in row and all(v for v in row.values()) for row in table)
    assert len({r['id'] for r in table})==len(table)
for row in build:
    expected=set(filter(None,row['reasons'][1:-1].split(',')))
    assert computed_reasons(row)==expected,row
    assert (row['eligible']=='true') == (not expected), row
    if row['expected_exit']!='2':
        assert (row['expected_exit']=='1')==(row['gate']=='true' and bool(expected)),row
assert all(r['eligible']=='false' for r in recovery)
assert {r['phase'] for r in recovery}>={'staging','prepared','old_saved','new_installed','restoring','association_committed','cleanup'}
assert next(r for r in bounds if r['id']=='B43')['maximum']==str(12*1024**2)
assert next(r for r in bounds if r['id']=='B54')['maximum']=='399980'
print(f"{len(build)} policy/result decisions, {len(recovery)} recovery rows, {len(bounds)} numeric boundaries structurally consistent")
