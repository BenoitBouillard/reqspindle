"""Generate deterministic presentation-only diagnostics, never an evaluator report."""
from copy import deepcopy
from pathlib import Path
import sys
from disclosure_probe import canonical, load

report = load('../evidence/approved-validate-first.json')
template = next(d for d in report['diagnostics'] if d['code']=='APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE')
d1 = deepcopy(template)
d1.update(artifact_id='EX-REQ-001', location={'source':'example','path':'docs/p.yaml'})
d1['identity']={'rule':d1['code'],'artifact':'EX-REQ-001',
                'relationship':{'type':'addresses','target':'EX-UC-001'}}
d2=deepcopy(d1)
d2.update(artifact_id='EX-REQ-002',severity='error',location={'source':'example','path':'docs/q.yaml'})
d2['identity']['artifact']='EX-REQ-002'
d3=load('build-result-0.1.valid.json')['diagnostics']['engineering'][0]
d3['location']={'source':'example','path':'docs/p.yaml'}
selected=[]
for i in range(1,1001):
    row=deepcopy(d1)
    row['artifact_id']=f'EX-REQ-{i:03d}'
    row['identity']['artifact']=row['artifact_id']
    if i==1:
        row['details_complete']=False
        row['related_location_count']=2
        row['related_locations']=[{'source':'example','path':'docs/q.yaml'}]
    selected.append(row)
target=Path(sys.argv[1])
target.mkdir()
(target/'clipped.json').write_bytes(canonical({'detected':1500,'exported':1000,'omitted':500,'selected':selected}))
(target/'explorer.json').write_bytes(canonical([d3,d2,d1]))
print('1000 ordered diagnostic records and 3 explorer unit records emitted')
