"""Independent finite models of the specified input/output cases, not product tests."""
from itertools import product
from pathlib import Path
import json
import sys

prior = Path(sys.argv[1])
reports = Path(__file__).resolve().parent
rules = {row['code']: row for row in json.loads((reports/'rules.json').read_text())['rules']}
diagnostic = json.loads((prior/'fixture-r2-28-configuration.json').read_text())['diagnostics'][0]
assert diagnostic['code']=='CONFIG_INVALID' and diagnostic['artifact_id'] is None
assert 'outcome' not in diagnostic and rules['CONFIG_INVALID']['category']=='integrity'
assert rules['APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE']['category']=='lifecycle'

# D52 only. Engineering rejection makes the engineering identity unavailable in all rows.
def admitted(authorized, safe_recovery, occupied, verified_inventory, match):
    if not authorized or not safe_recovery:
        return False
    return not occupied or (verified_inventory and match)

# Authorized, safe recovery, occupied, valid managed inventory, portal UUID matches.
cases={
    'matching_UUID_occupied': ((True,True,True,True,True), True),
    'absent_UUID_occupied': ((True,True,True,True,False),False),
    'absent_UUID_empty': ((True,True,False,False,False),True),
    'different_UUID_occupied': ((True,True,True,True,False),False),
    'matching_UUID_invalid_inventory': ((True,True,True,False,True),False),
    'matching_UUID_unauthorized': ((False,True,True,True,True),False),
    'matching_UUID_unsafe_recovery': ((True,False,True,True,True),False),
}
for name,(inputs,expected) in cases.items():
    assert admitted(*inputs)==expected
    print('D52', name, 'admitted' if expected else 'denied')

states='MNUXA'
orders={'OR':'MXUNA','AND':'NXUAM'}
def evaluate(operator, values):
    return min(values,key=orders[operator].index)

def negate(value):
    return {'M':'N','N':'M'}.get(value,value)

for operator,expected in {
    'OR':('MMMMM','MNUXN','MUUXU','MXXXX','MNUXA'),
    'AND':('MNUXA','NNNNN','UNUXU','XNXXX','ANUXA'),
}.items():
    rows=tuple(''.join(evaluate(operator,(x,y)) for y in states) for x in states)
    assert rows==expected
    print('R2-19A',operator,'rows for MNUXA:',','.join(rows))
assert ''.join(map(negate,states))=='NMUXA'
assert negate(evaluate('OR',('A','N')))=='M'
assert evaluate('AND',(negate('A'),negate('N')))=='A'
rows=[('A1','Motor','motor','approved'),('A2','Motor','power','approved'),
      ('A3','Motor','motor','draft'),('A4','Sensor','power','approved'),
      ('A5','Motor','other','approved')]
matches=sorted((id_ for id_,title,tag,status in rows
                if 'motor' in title.casefold() and tag in {'motor','power'}
                and status=='approved'),reverse=True)
assert matches==['A2','A1']
print('R2-19B admissible product query/facets result:', matches)

def outcome_predicate(field_state, value, selection):
    if field_state in {'U','X'}:
        return field_state
    if field_state=='absent':
        return 'M' if selection=='no_outcome' else 'A'
    return 'M' if selection==value else 'N'

fields=[('d1','present','violated'),('d2','present','violated'),('d3','absent',None),
        ('waived-control','present','waived'),('unknown','U',None),('unavailable','X',None)]
no_outcome={k:outcome_predicate(s,v,'no_outcome') for k,s,v in fields}
assert no_outcome==dict(d1='N',d2='N',d3='M', **{'waived-control':'N','unknown':'U','unavailable':'X'})
assert outcome_predicate('absent',None,'violated')=='A'
assert outcome_predicate('present','waived','waived')=='M'
assert 'outcome' not in diagnostic
print('R2-28 no_outcome states:',no_outcome,'ordinary violated predicate on d3: A')

records={'X1':('R1','pending','recommend_acceptance'),
         'Y1':('R1','reviewed','recommend_rejection'),
         'X2':('R2','reviewed','undecided'),
         'X3':('R3','in_review','undecided')}
def groups(selected,field,values):
    return {value: sorted(rev for rev,key in selected.items()
                          if key is not None and records[key][0]==rev and records[key][field]==value)
            for value in values}
progress=('pending','reviewed','in_review')
dispositions=('recommend_acceptance','recommend_rejection')
for name,key,expected in [('X1','X1', (['R1'],['R2'],['R3'])),
                          ('Y1','Y1', ([],['R1','R2'],['R3'])),
                          ('cleared',None, ([],['R2'],['R3']))]:
    selected={'R1':key,'R2':'X2','R3':'X3'}
    observed=groups(selected,1,progress)
    assert tuple(observed.values())==expected
    selected_dispositions=groups(selected,2,dispositions)
    assert selected_dispositions=={
        'recommend_acceptance':['R1'] if key=='X1' else [],
        'recommend_rejection':['R1'] if key=='Y1' else []}
    print('R2-44',name,observed,selected_dispositions,'R1 availability:',
          'available' if key else 'unavailable; not a negative')
assert records['X1']==('R1','pending','recommend_acceptance')
assert records['Y1']==('R1','reviewed','recommend_rejection')
