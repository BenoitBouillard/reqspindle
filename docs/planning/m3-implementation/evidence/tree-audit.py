import collections
import json
from pathlib import Path
import subprocess
import sys

import yaml

REVIEWED = 'f923f8579c185fb8707a454774b288882520c8c9'
MERGE = '521479988f10245a13a397a59eac1de31ef17e52'
APPROVAL = '175e122941c319aa4d2f89b176bdf0f1fb8bf1ea'
BASELINE = '1e3fbd4fefce746599a01daf8f05da36a8228124'
ARCHIVE = '6690094cf2fef4420d362c045dc8123aa7267106'

def git(*args):
    return subprocess.check_output(['git', *args], text=True)

def tree(rev):
    return {path: meta for line in git('ls-tree', '-r', rev).splitlines()
            for meta, path in [line.split('\t', 1)]}

assert git('show', '-s', '--format=%P', MERGE).split() == [REVIEWED, ARCHIVE]
assert git('rev-parse', BASELINE + '^', APPROVAL + '^').split() == [APPROVAL, MERGE]
for ancestor in ('v0.1.0', 'v0.2.0', REVIEWED, ARCHIVE, MERGE, APPROVAL):
    subprocess.run(['git', 'merge-base', '--is-ancestor', ancestor, BASELINE], check=True)

old, merged, archived = map(tree, (REVIEWED, MERGE, ARCHIVE))
added = merged.keys() - old.keys()
assert all(merged[k] == v for k, v in old.items())
assert all(merged[k] == archived[k] and k.startswith('docs/reviews/') for k in added)
assert len(old) == 158 and len(added) == 90
assert git('diff', '--name-only', MERGE, APPROVAL).splitlines() == ['docs/reviews/m3-baseline-approval.md']

promotions = {}
baseline = tree(BASELINE)
changed = {p for p in merged if merged[p] != baseline[p]}
expected_status_files = {
    'docs/requirements/m3.yaml': 85,
    'docs/requirements/requirements.yaml': 8,
    'docs/use-cases/m3.yaml': 9,
    'tests/acceptance/m3.yaml': 88,
}
for path, count in expected_status_files.items():
    first = git('show', f'{MERGE}:{path}')
    second = git('show', f'{BASELINE}:{path}')
    one, two = (yaml.safe_load(v)['artifacts'] for v in (first, second))
    promoted = []
    for before, after in zip(one, two, strict=True):
        if before == after:
            continue
        assert (path == 'docs/use-cases/m3.yaml' or before['milestone'] == 'M3') and before['status'] == 'draft'
        assert after == (before | {'status': 'approved'})
        promoted.append(after['id'])
    assert len(promoted) == count
    assert second.replace('    status: approved\n', '    status: draft\n') == first.replace('    status: approved\n', '    status: draft\n')
    promotions[path] = promoted
    changed.remove(path)
for num, name in [(9, 'generation'), (10, 'workspace'), (11, 'publication')]:
    path = f'docs/decisions/adr-{num:03}-m3-{name}.md'
    diff = git('diff', '--unified=0', MERGE, BASELINE, '--', path)
    lines = [line for line in diff.splitlines() if line.startswith(('+', '-')) and not line.startswith(('+++', '---'))]
    assert len(lines) == 4 and all('status' in line.lower() or 'disposition' in line for line in lines), lines
    changed.remove(path)
assert changed == {'docs/planning/m3-open-questions.md', 'docs/planning/roadmap.md', 'docs/reviews/m3-specification-resolution.md'}
new = baseline.keys() - merged.keys()
assert new == {'docs/reviews/m3-baseline-approval.md'}
run = Path(sys.argv[1])
reports = [json.loads((run / f'{key}-validate-first.json').read_bytes()) for key in ('reviewed','approved')]
before, after = reports
def by_id(report):
    return {entry['record']['id']: entry for entry in report['graph']['artifacts']}
old_entries, new_entries = map(by_id, reports)
assert old_entries.keys() == new_entries.keys()
assert before['graph']['incoming'] == after['graph']['incoming']
all_promoted = set(sum(promotions.values(), []))
for key, entry in old_entries.items():
    want = {**entry, 'record': entry['record'] | {'status': 'approved'}} if key in all_promoted or key in {'RSP-ADR-009','RSP-ADR-010','RSP-ADR-011'} else entry
    if key in {'RSP-ADR-009','RSP-ADR-010','RSP-ADR-011'}:
        want['record']['disposition'] = 'accepted'
    assert want == new_entries[key], key
keyed = lambda ds: {json.dumps(d, sort_keys=True): d for d in ds}
old_d, new_d = [keyed(r['diagnostics']) for r in reports]
assert old_d.keys() <= new_d.keys()
added_d = [new_d[k] for k in sorted(new_d.keys() - old_d.keys())]
assert len(added_d) == 11
for row in added_d:
    ident = row['identity']
    assert row['code'] == 'APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE'
    assert ident['artifact'] in all_promoted
    assert new_entries[ident['relationship']['target']]['record']['status'] == 'draft'
assert sum(len(e['record'].get('relationships', [])) for e in new_entries.values()) == 797
print(json.dumps({
    'identities': {r: git('show','-s','--format=%H %T %P',r).strip() for r in
                   (BASELINE, APPROVAL, MERGE, ARCHIVE, REVIEWED, 'v0.2.0^{}', 'v0.1.0^{}')},
    'unchanged_at_merge': len(old), 'archived_files': len(added),
    'promotions': promotions, 'planning_review_files': sorted(changed),
    'summary': before['summary'], 'approved_summary': after['summary'],
    'added_diagnostics': added_d,
    'changed_policy_rows': [{'reviewed': a, 'approved': b} for a,b in
                            zip(before['policy_results'],after['policy_results'],strict=True) if a != b]
}, indent=2))
