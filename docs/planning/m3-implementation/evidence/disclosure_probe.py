"""Planning oracle for disclosure projections and delivery sequences."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'fixtures'
MANDATORY = ('original', 'contributor', 'annotation_type', 'target', 'body')
EXCLUDED = ('projection_id', 'projection_fingerprint', 'schema_version', 'kind')

def load(name):
    return json.loads((FIXTURES / name).read_bytes())

def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def preimage(record):
    return {'domain': 'reqspindle-disclosure-v1', **{k: v for k, v in record.items() if k not in EXCLUDED}}

def build_projections():
    p = load('disclosure-projection-0.1.valid.json')
    r = load('feedback-0.1.valid.json')['payload']['contributions'][0]
    project = r['project_id']
    marker = hashlib.sha256(b'fingerprints-secret').hexdigest()
    optional = {
        'title':'SECRET_TITLE', 'proposed_content':'SECRET_PROPOSAL', 'rationale':'SECRET_RATIONALE',
        'priority':'high', 'secondary_refs':[{'type':'artifact','project_id':project,'artifact_id':'EX-REQ-991'}],
        'generation_id':hashlib.sha256(b'generation-secret').hexdigest(),
        'source_key':'secret-source', 'head':hashlib.sha1(b'head-secret').hexdigest(),
        'cleanliness':'dirty','path':'secret_dir/PATH.md','location':{'source':'example','path':'secret_dir/LOC.md'},
        'diagnostic_scope':{'availability':'unavailable'},
        'fingerprints':[{'profile':'artifact-content-v1','algorithm':'sha256','completeness':'complete','digest':marker}],
        'snapshot':{'complete':True,'omitted':[],'fields':[{'selector':'/title','value':'SECRET_SNAPSHOT'}]},
        'previous_revision_id':'99999999-0000-4000-8000-000000000001',
        'created_at':'2026-03-16T13:14:15Z','updated_at':'2026-09-10T01:02:03Z',
    }
    source_keys = ('source_key','head','cleanliness','path','location')
    r.update({k: optional[k] for k in ('title','proposed_content','rationale','priority','secondary_refs',
                                      'previous_revision_id','created_at','updated_at')})
    context = r['original_context']
    for k in ('generation_id','diagnostic_scope','fingerprints','snapshot'):
        context['omissions'][k] = 'disclosed'
        context[k] = deepcopy(optional[k])
    context['omissions']['source']='disclosed'
    # Original context carries source provenance in its own existing grouped shape.
    context['source']={'source':optional['source_key'],'head':optional['head'],'cleanliness':optional['cleanliness'],
                       'path':optional['path'],'location':optional['location']}
    r['selected_context']=deepcopy(context)
    optional['original_contribution_digest'] = digest({'domain':'reqspindle-original-contribution-v1','value':r})
    assert set(optional)==set(p['omissions'])
    cases=[]
    for i, selection in enumerate([(), ('snapshot',), *((k,) for k in optional if k!='snapshot'),tuple(optional)]):
        record = deepcopy(p)
        record['projection_id'] = f'12345678-0000-4000-8000-{200+i:012}'
        record['selected']={k:optional[k] for k in selection}
        record['omissions']={k:'disclosed' if k in selection else 'omitted_by_exporter' for k in optional}
        record['projection_fingerprint']=digest(preimage(record))
        cases.append({'id': 'minimal' if not selection else '+'.join(selection),'projection':record})
    mixed = deepcopy(cases[0]['projection'])
    mixed['projection_id']='12345678-0000-4000-8000-000000000301'
    mixed['omissions']['updated_at']='unavailable_in_original'
    mixed['omissions']['snapshot']='omitted_in_original'
    mixed['projection_fingerprint']=digest(preimage(mixed))
    mixed_original=deepcopy(r)
    del mixed_original['updated_at']
    for name in ('original_context','selected_context'):
        del mixed_original[name]['snapshot']
        mixed_original[name]['omissions']['snapshot']='omitted_by_exporter'
    return {'mixed_original':mixed_original, 'original':r, 'optional_values':optional, 'projection_cases':cases,
            'mixed_omissions':mixed,
            'private_note':'SECRET_UNRELATED_NOTE','reviewer_summary':'Reviewer 1 summary only',
            'sequences':[
                {'id':'response-late-original','input':['S1/P1/R1','R2','R1','S1 repeat'],
                 'expected':['unresolved','unresolved','correlated R1','duplicate S1']},
                {'id':'delete-default','input':['R1+P1+P2+S1','delete R1 default','merge prior backup'],
                 'expected':['live','R1/P1/P2 absent; S1 refs only','suppressed R1/P1/P2']},
                {'id':'retain-exact','input':['R1+P1+P2','delete R1 retain P2','replay exact P2','delete P2','replay P2'],
                 'expected':['live','P2 only, limited representation','duplicate P2','P2 absent','suppressed P2']},
                {'id':'incoming-tombstone','input':['live R1','preview incoming tombstone','cancel','preview and confirm default'],
                 'expected':['live','conflict requires choice','byte-identical live','R1/P1/P2 removed atomically']},
                {'id':'restore','input':['prior exact backup','tombstoned live','preview full restore','confirm','erase'],
                 'expected':['backup intact','not restored','resurrection listed','prior bodies restored','empty local; external unchanged']},
            ]}

def surfaces(record, summary):
    line = canonical(record).decode()
    fence = '```'
    while fence in line or fence in summary:
        fence += '`'
    markdown = ('## Limited representation\n\n'+fence+'json\n'+line+fence+
                '\n\n## Reviewer note\n\n'+fence+'text\n'+summary+'\n'+fence+'\n')
    return {'preview':line,'json':line,'markdown':markdown,
            'filename':'handoff_'+record['projection_id']+'.json',
            'metadata':record['projection_id'],'index':record['projection_fingerprint'],
            'preimage':canonical(preimage(record)).decode()}

def main():
    path=FIXTURES/'disclosure-cases.json'
    if '--write' in sys.argv:
        rows=build_projections()
        rows['minimal_surfaces']=surfaces(rows['projection_cases'][0]['projection'],rows['reviewer_summary'])
        path.write_text(json.dumps(rows,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    rows=load(path.name)
    original=rows['original']
    p1=rows['projection_cases'][0]['projection']
    assert p1['original']=={k:original[k] for k in p1['original']}
    for k in ('target','contributor','annotation_type','body'):
        assert p1[k]==original[k]
    assert rows['minimal_surfaces']==surfaces(p1,rows['reviewer_summary'])
    assert len({c['projection']['projection_id'] for c in rows['projection_cases']})==len(rows['projection_cases'])
    assert len({c['projection']['projection_fingerprint'] for c in rows['projection_cases']})==len(rows['projection_cases'])
    assert digest(preimage(p1|{'projection_id':'another-transport-id'}))==p1['projection_fingerprint']
    for entry in rows['projection_cases']:
        record=entry['projection']
        assert digest(preimage(record))==record['projection_fingerprint']
        assert {k for k,v in record['omissions'].items() if v=='disclosed'}==record['selected'].keys()
        assert all(rows['optional_values'][k]==v for k,v in record['selected'].items())
        representation=surfaces(record,rows['reviewer_summary'])
        for key in rows['optional_values'].keys()-record['selected'].keys():
            token=canonical(rows['optional_values'][key]).decode().strip()
            assert all(token not in value for value in representation.values()), (entry['id'],key)
        assert all(rows['private_note'] not in value for value in representation.values())
    assert rows['mixed_omissions']['omissions']['updated_at']=='unavailable_in_original'
    assert rows['mixed_omissions']['omissions']['snapshot']=='omitted_in_original'
    assert 'updated_at' not in rows['mixed_original']
    assert all('snapshot' not in rows['mixed_original'][name] and
               rows['mixed_original'][name]['omissions']['snapshot']=='omitted_by_exporter'
               for name in ('original_context','selected_context'))
    assert digest(preimage(rows['mixed_omissions']))==rows['mixed_omissions']['projection_fingerprint']
    print(f"{len(rows['projection_cases'])} projection selections, 7 output surfaces, 4 omission states")
    print(f"{len(rows['sequences'])} future runtime replay/restore observation sequences specified")

if __name__=='__main__':
    main()
