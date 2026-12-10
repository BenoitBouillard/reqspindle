"""Planning-only cross-contract examples. No candidate runtime is invoked."""
import base64
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from disclosure_probe import FIXTURES, ROOT, canonical, digest, load, preimage

REPO = ROOT.parents[2]
SCHEMAS = {p.name.removesuffix('.schema.json'): json.loads(p.read_bytes()) for p in (ROOT / 'schemas').glob('*.schema.json')}
ALL = list(SCHEMAS.values()) + [json.loads(p.read_bytes()) for p in (REPO / 'schemas').glob('*.schema.json')]
REGISTRY = Registry().with_resources((s['$id'], Resource.from_contents(s)) for s in ALL)

def schema(name, data, definition=None):
    spec = SCHEMAS[name]
    if definition:
        spec = {'$ref': spec['$id']+'#/$defs/'+definition}
    Draft202012Validator(spec, registry=REGISTRY, format_checker=FormatChecker()).validate(data)

def need(condition, reason):
    if not condition:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def distinct(keys, reason):
    keys = list(keys)
    need(len(keys)==len(set(keys)),reason)

def nested_nodes(value):
    yield value
    if isinstance(value, dict):
        for item in value.values():
            yield from nested_nodes(item)
    elif isinstance(value, list):
        for item in value:
            yield from nested_nodes(item)

def project_refs(data, project):
    for node in nested_nodes(data):
        if isinstance(node, dict) and 'project_id' in node:
            need(node['project_id']==project,'project-binding')

def counts(validation, engineering):
    if validation['restitution'] is None:
        need(engineering is None,'unavailable-restitution')
        return
    rs = validation['restitution']
    n = rs['diagnostic_counts']
    need(n['detected']==n['exported']+n['omitted'] and n['exported']==len(engineering),'diagnostic-arithmetic')
    need(rs['diagnostics_complete']==(n['omitted']==0),'diagnostic-completeness')

def build(data):
    generation, validation, publication = (data[key] for key in ('generation','validation','publication'))
    counts(validation, data['diagnostics']['engineering'])
    active = data['destination']['active_generation_verified'] is True
    verified = generation['status']=='verified'
    mode=generation['mode']
    need(verified==all(generation[k] is not None for k in ('mode','manifest_digest','content_fingerprint')),'generation-identity')
    need(verified or all(generation[k] is None for k in ('mode','manifest_digest','content_fingerprint')),'partial-unverified-generation')
    need(not active or verified,'active-unverified')
    reasons=[]
    if not active:
        reasons.append('NO_VERIFIED_ACTIVATION')
    if data['status']=='failure':
        reasons.append('BUILD_FAILURE')
    if publication['policy'] is None:
        reasons.append('POLICY_NOT_ESTABLISHED')
    elif active:
        policy=publication['policy']
        if policy=='validated' and validation['exit_code']!=0:
            reasons.append('VALIDATION_NOT_SUCCESS')
        elif policy=='integrity_valid' and (mode!='engineering' or validation['integrity']!='valid' or not validation['evaluation_complete']):
            reasons.append('INTEGRITY_NOT_VALID')
        elif policy=='diagnostic_allowed' and mode not in ('engineering','diagnostic_only'):
            reasons.append('MODE_NOT_ALLOWED')
        cleanliness=data['provenance']['cleanliness']
        if publication['require_clean'] and cleanliness!='clean':
            reasons.append('CLEAN_REQUIRED_'+cleanliness.upper())
    need(publication['reasons']==sorted(reasons) and publication['eligible']==(not reasons),'publication-decision')
    expected_exit={'success':0,'gate_rejected':1,'failure':2}[data['status']]
    need(data['exit_code']==expected_exit,'envelope-exit')
    if expected_exit in (0,1):
        need(active and data['destination']['state']=='activated','success-activation')
        need((expected_exit==1)==(publication['gate_requested'] and not publication['eligible']),'gate-exit')
    if active and data['stages']['engineering_configuration']=='rejected':
        need(mode=='diagnostic_only' and validation['status']=='invalid' and validation['exit_code']==1
             and validation['graph_available'] is False and not validation['evaluation_complete']
             and data['provenance']['sources']==[] and data['provenance']['project'] is None
             and data['stages']['evaluation']==data['stages']['resources']=='not_run','d52-lanes')

def settings(data):
    portal=data.get('portal',{})
    links=portal.get('source_links',{})
    for value in links.values():
        u=urlsplit(value.partition('{')[0])
        need(u.scheme in ('http','https') and u.hostname and not u.username and '}' not in u.netloc
             and re.search(r'^https?://[^/{}?#]+(?:[/?#]|$)',value) is not None,'source-link-authority')
    for item in portal.get('resources',{}).get('include',[]):
        need(not any(part in ('','.','..') for part in item.split('/')) and '\\' not in item and ':' not in item,'pattern-confinement')

def normalized(data):
    counts(data['evaluation'],data['diagnostics'])
    need(len(set(x['code'] for x in data['catalogue']))==43,'installed-rules')
    need(len(data['diagnostics'])==len(data['diagnostic_scope']),'scope-cardinality')
    if data['mode']=='diagnostic_only':
        need(data['graph'] is None and data['evaluation']['graph_available'] is False,'diagnostic-graph')
    if data['evaluation']['evaluation_complete']:
        need(data['results'] is not None and len(data['results'])==15,'outcome-cardinality')
    else:
        need(data['results'] is None,'incomplete-outcome')

def inventory(rows):
    paths=[x['path'] for x in rows]
    need(paths==sorted(paths),'inventory-order')
    distinct((path.casefold() for path in paths),'inventory-unique')
    need(all(not any(s in ('','.','..') for s in path.split('/')) for path in paths),'inventory-path')
    need(sum(row['size'] for row in rows)<=1073741824,'inventory-budget')

def proof_fixture():
    n=load('normalized-input-1.valid.json')
    b=load('portal-data-0.1.valid.json')
    m=load('portal-manifest-0.1.valid.json')
    pref = {k:v for k,v in n['portal_options'].items() if k!='output_dir'}
    source = {'mode':n['mode'],'facts':b['facts'],'graph':n['graph'],'catalogue':n['catalogue'],
              'settings':n['settings'],'waivers':n['waivers'],'results':n['results'],'diagnostics':n['diagnostics'],
              'diagnostic_scope':n['diagnostic_scope'],'waiver_usage':n['waiver_usage'],'options':pref,
              'resources':[],'omissions':[],'generator_version':m['generator_version'],'assets':[],'templates':[]}
    proof={'domain':'reqspindle-generation-v1','input':source}
    m['generation_id']=digest(proof)
    b['generation_id']=m['generation_id']
    files={'generation.json':canonical(proof),'index.html':b'x','portal.json':canonical(b)}
    m['inventory']=[{'path':k,'size':len(files[k]),'sha256':sha(files[k])} for k in sorted(files)]
    m['content_fingerprint']=digest({'domain':'reqspindle-content-v1','inventory':m['inventory']})
    return proof,b,m,files

def portal_data(data,proof):
    need(data['generation_id']==digest(proof),'generation-provenance')
    need(data['facts']==proof['input']['facts'] and data['mode']==proof['input']['mode'],'portal-facts')

def manifest(data, proof, files):
    inventory(data['inventory'])
    need(data['generation_id']==digest(proof) and data['generation_proof']=='generation.json'
         and data['ownership']['project_id']==data['provenance']['project_id'],'manifest-proof-binding')
    need(data['content_fingerprint']==digest({'domain':'reqspindle-content-v1','inventory':data['inventory']}),'manifest-content')
    need(set(files)=={r['path'] for r in data['inventory']},'manifest-exhaustive')
    need(all(sha(files[r['path']])==r['sha256'] and len(files[r['path']])==r['size'] for r in data['inventory']),'manifest-payload')

def identity(data):
    if data['domain']=='reqspindle-content-v1':
        inventory(data['inventory'])
    else:
        need('output_dir' not in data['input']['options'],'identity-physical-path')

def url(data):
    facets=data.get('facets',[])
    distinct((f['facet'] for f in facets),'facet-unique')
    need(len(canonical(data))-1<=4096,'state-bytes')
    need(not (data.get('sort',{}).get('field')=='relevance' and not data.get('query')),'relevance-without-query')

def projection(data):
    project_refs(data,data['original']['project_id'])
    need({k for k,v in data['omissions'].items() if v=='disclosed'}==set(data['selected']),'omission-selection')
    need(digest(preimage(data))==data['projection_fingerprint'],'projection-digest')

def workspace(data):
    project_refs(data,data['project_id'])
    contributions=data['contributions']
    keys={r['contribution_revision_id']:r for r in contributions}
    distinct((r['contribution_revision_id'] for r in contributions),'revision-unique')
    for entry in contributions:
        seen=set()
        parent=entry.get('previous_revision_id')
        while parent in keys:
            need(parent not in seen and parent!=entry['contribution_revision_id'],'revision-cycle')
            seen.add(parent)
            need(keys[parent]['annotation_id']==entry['annotation_id'],'predecessor-binding')
            parent=keys[parent].get('previous_revision_id')
    projections={p['projection_id']:p for p in data['disclosure_projections']}
    distinct((p['projection_id'] for p in data['disclosure_projections']),'projection-unique')
    for p in projections.values():
        projection(p)
    for r in data['projection_retention_exceptions']:
        need(r['projection_id'] in projections and projections[r['projection_id']]['original']==r['original'],'retention-live-binding')
    need(len(canonical(data))<=12*1024**2,'workspace-bytes')

def exchange(data):
    project_refs(data,data['project_id'])
    kind=data['package_kind']
    payload=data['payload']
    if kind=='workspace_backup':
        workspace(payload)
    elif kind=='engineering_handoff':
        for p in payload['disclosure_projections']:
            projection(p)
        need(bool(payload['originals'] or payload['disclosure_projections']),'empty-handoff')
    elif kind=='feedback':
        need(bool(payload['contributions']),'empty-feedback')
        distinct((r['contribution_revision_id'] for r in payload['contributions']),'package-duplicate')
    elif kind=='feedback_response':
        need(bool(payload['responses']),'empty-response')
        distinct((r['response_id'] for r in payload['responses']),'response-duplicate')

def context(data):
    if data['profile']=='field-value-v1':
        field=data['target']['pointer']
        need(re.fullmatch(r'/(?:title|description|body|tags|status|type)(?:/(?:[^/~]|~[01])*)?',field)
             and not re.search(r'/[0-9]+(?:/|$)',field),'field-selector')

def resources(data):
    entries=data['resources']
    distinct(((r['source'],r['path']) for r in entries),'resource-unique')
    need(sum(r['size'] for r in entries)<=64*1024**2,'resource-total')
    for r in entries:
        blob=base64.b64decode(r['bytes_base64'],validate=True)
        need(len(blob)==r['size'] and sha(blob)==r['sha256'] and
             base64.b64encode(blob).decode()==r['bytes_base64'],'resource-content')

def association(data):
    if 'association_version' in data:
        ids=[data[x] for x in ('root','parent','active')]
        need(all(p.get('birth_ns') is not None or p['platform']=='windows' for p in ids),'ownership-birth')
        need(len({p['platform'] for p in ids})==1,'ownership-platform')
    else:
        distinct((data[k] for k in ('active_leaf','backup_leaf','stage_leaf','association_leaf')),'transaction-leaves')
        need(data['phase']=='staging' or data['new_manifest_digest'] is not None,'transaction-prepared-digest')

def set_field(obj, path, value):
    for key in path[:-1]:
        obj=obj[key]
    obj[path[-1]]=value

def main():
    proof,data,m,files=proof_fixture()
    stored=load('portal-semantic-proof.json')
    assert stored=={'preimage':proof,'bootstrap':data,'manifest':m,'files_base64':
                    {k:base64.b64encode(v).decode() for k,v in files.items()}}
    p=load('disclosure-cases.json')['projection_cases'][0]['projection']
    w=load('workspace-0.1.valid.json')
    w['disclosure_projections']=[p]
    backup=load('workspace-backup-0.1.valid.json')|{'payload':w}
    handoff=load('engineering-handoff-0.1.valid.json')
    handoff['payload']['disclosure_projections']=[p]
    cases=[
        ('project-config-0.3', settings,None,('portal','resources'),{'include':['../x']},'pattern-confinement'),
        ('build-result-0.1', build,None,('publication','eligible'),False,'publication-decision'),
        ('normalized-input-1',normalized,None,('diagnostic_scope',),[],'scope-cardinality'),
        ('portal-manifest-0.1',lambda a:manifest(a,proof,files),m,('content_fingerprint',),'0'*64,'manifest-content'),
        ('portal-data-0.1',lambda a:portal_data(a,proof),data,('generation_id',),'0'*64,'generation-provenance'),
        ('identities-1',identity,None,('inventory',),[m['inventory'][0],m['inventory'][0]],'inventory-unique'),
        ('url-state-1',url,None,('query',),'','relevance-without-query'),
        ('workspace-0.1',workspace,w,('contributions',),w['contributions']*2,'revision-unique'),
        ('workspace-backup-0.1',exchange,backup,('project_id',),'12345678-0000-4000-8000-000000000099','project-binding'),
        ('feedback-0.1',exchange,None,('payload','contributions'),[],'empty-feedback'),
        ('engineering-handoff-0.1',exchange,handoff,('payload','disclosure_projections'),[],'empty-handoff'),
        ('feedback-response-0.1',exchange,None,('payload','responses'),[],'empty-response'),
        ('disclosure-projection-0.1',projection,p,('projection_fingerprint',),'0'*64,'projection-digest'),
        ('context-profiles-1',context,None,('target','pointer'),'/tags/0','field-selector'),
        ('supplemental-resources-0.1',resources,None,('resources',0,'size'),68,'resource-content'),
        ('managed-transaction-1',association,None,('active','birth_ns'),None,'ownership-birth'),
    ]
    for name,check,positive,path,value,reason in cases:
        good=positive if positive is not None else load(name+'.valid.json')
        if name=='project-config-0.3' and 'portal' not in good:
            good['portal']={}
        schema(name,good)
        check(good)
        bad=deepcopy(good)
        set_field(bad,path,value)
        schema(name,bad)
        try:
            check(bad)
        except ValueError as exc:
            assert str(exc)==reason,(name,str(exc),reason)
        else:
            raise AssertionError((name,'accepted semantic mutant'))
        print(f'{name}: valid accepted, shape-valid semantic mutant rejected ({reason})')
    schema('identities-1',proof)
    schema('workspace-0.1',load('disclosure-cases.json')['original'],'contribution')
    for entry in load('disclosure-cases.json')['projection_cases']:
        schema('disclosure-projection-0.1',entry['projection'])
        projection(entry['projection'])
    from jsonschema.exceptions import ValidationError
    original=load('disclosure-cases.json')['original']
    full=deepcopy(handoff)
    full['payload']['disclosure_projections']=[]
    full['payload']['originals']=[original]
    schema('engineering-handoff-0.1',full)
    exchange(full)
    assert canonical(full['payload']['originals'][0])==canonical(original)
    mixed=load('disclosure-cases.json')
    schema('workspace-0.1',mixed['mixed_original'],'contribution')
    schema('disclosure-projection-0.1',mixed['mixed_omissions'])
    projection(mixed['mixed_omissions'])
    for path in [('original',k) for k in ('project_id','annotation_id','contribution_revision_id')]+[
            (k,) for k in ('target','body','contributor','annotation_type')]:
        bad=deepcopy(p)
        container=bad if len(path)==1 else bad[path[0]]
        del container[path[-1]]
        try:
            schema('disclosure-projection-0.1',bad)
        except ValidationError:
            pass
        else:
            raise AssertionError(('mandatory omission accepted',path))
    print('full original forwarding exact, 7 independently rejected mandatory omissions and mixed omitted-state fixture')
    if '--write' in sys.argv:
        snapshot={'preimage':proof,'bootstrap':data,'manifest':m,'files_base64':
                  {k:base64.b64encode(v).decode() for k,v in files.items()}}
        (FIXTURES/'portal-semantic-proof.json').write_text(json.dumps(snapshot,indent=2,sort_keys=True)+'\n')
    print('16 root pairs, linked portal proof, original contribution and 20 projection selections')

if __name__=='__main__':
    main()
