"""Planning vectors for the independent review's P09 counterexamples."""
from copy import deepcopy
import json
from pathlib import Path
from urllib.parse import quote

from disclosure_probe import canonical, digest, load
from semantic_contracts import (build, exchange, normalized, proof_fixture, schema,
                                selected_scope, sha, verify_delivery, workspace)

def reject(fn, label):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('accepted counterexample '+label)

def build_cases():
    d52=load('build-result-0.1.valid.json')
    proof,b,m,files=proof_fixture()
    d52['generation']['manifest_digest']=sha(canonical(m))
    d52['generation']['content_fingerprint']=m['content_fingerprint']
    verify_delivery(d52,0,canonical(m),m,proof,files)
    reject(lambda:verify_delivery(d52,2,canonical(m),m,proof,files),'exit')
    reject(lambda:verify_delivery(d52,0,canonical(m),m,proof,files|{'index.html':b'wrong'}),'payload')
    reject(lambda:verify_delivery(d52,0,canonical(m)+b'\n',m,proof,files),'manifest')
    warning=deepcopy(d52)
    historical=load('../evidence/approved-validate-first.json')
    v=warning['validation']
    v.update(status='success',exit_code=0,integrity='valid',evaluation_complete=True,
             graph_available=True,policy_compliance='non_compliant',summary=historical['summary'])
    v['restitution']={'diagnostics_complete':True,'diagnostic_counts':{'detected':68,'exported':68,'omitted':0}}
    warning['diagnostics']['engineering']=historical['diagnostics']
    warning['provenance']['cleanliness']='clean'
    warning['generation']['mode']='engineering'
    warning['stages'].update(engineering_configuration='completed',evaluation='completed',resources='completed')
    warning['settings']['publication.policy']['value']='validated'
    warning['publication']['policy']='validated'
    cleanup=deepcopy(warning)
    cleanup.update(status='failure',exit_code=2)
    cleanup['stages']['activation']='failed'
    cleanup['destination']['state']='recovery_required'
    cleanup['publication'].update(eligible=False,reasons=['BUILD_FAILURE'])
    result=deepcopy(cleanup)
    result['destination']['state']='activated'
    result['stages']['activation']='completed'
    result['diagnostics']['portal']=[{'code':'BUILD_RESULT_FAILED','severity':'error',
                                    'stage':'eligibility','message':'Result construction failed.'}]
    tested=0
    for name,value in [('d52',d52),('warning',warning),('cleanup',cleanup),('result',result)]:
        schema('build-result-0.1',value)
        build(value)
        for stage in value['stages']:
            broken=deepcopy(value)
            state=value['stages'][stage]
            broken['stages'][stage]='completed' if state=='not_run' else 'not_run'
            # Stages are terminal observations, not explanatory markup. The chosen opposite must be impossible.
            reject(lambda: build(broken),name+'-'+stage)
            tested+=1
        for key,new in [('status','success' if name in ('cleanup','result') else 'failure'),('exit_code',1)]:
            broken=value|{key:new}
            reject(lambda:build(broken),name+'-'+key)
            tested+=1
        for key,new in [('eligible',not value['publication']['eligible']),('policy','integrity_valid')]:
            broken=deepcopy(value)
            broken['publication'][key]=new
            reject(lambda:build(broken),name+'-'+key)
            tested+=1
    return tested

def scopes():
    data=load('normalized-input-1.valid.json')
    schema('normalized-input-1',data)
    normalized(data)
    broken=deepcopy(data)
    broken['diagnostic_scope'][0]['fact']={'availability':'established','origin':'same_run_policy_adjudicator',
        'kind':'lifecycle_policy','candidate':{'rule':'APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE','artifact':'EX-REQ-991'},
        'context_key':'approved','original_lifecycle':'approved'}
    schema('normalized-input-1',broken)
    reject(lambda:normalized(broken),'forged scope')
    d=load('../evidence/approved-validate-first.json')['diagnostics'][-1]
    fact=deepcopy(broken['diagnostic_scope'][0]['fact'])
    fact['candidate']=d['identity']
    selected={'ordinal':10,'record_sha256':digest(d),'fact':fact}
    schema('shared',selected,'selected_scope')
    selected_scope(d,selected,10,'approved')
    reject(lambda:selected_scope(d,selected,11,'approved'),'swapped ordinal on equal key')
    reject(lambda:selected_scope(d|{'details_complete':False},selected,10),'changed clipped detail')
    reject(lambda:selected_scope(d,selected,10,'draft'),'altered lifecycle')
    hygiene=deepcopy(d)
    hygiene['code']='WAIVER_UNUSED'
    hygiene['identity']=d['identity']|{'rule':'WAIVER_UNUSED','waiver_rule':d['identity']['rule']}
    h={'ordinal':0,'record_sha256':digest(hygiene),'fact':{'availability':'established','origin':'same_run_policy_adjudicator',
         'kind':'waiver_hygiene','context_key':None,'original_lifecycle':None,'candidate':hygiene['identity']}}
    schema('shared',h,'selected_scope')
    selected_scope(hygiene,h,0)
    reject(lambda:selected_scope(hygiene,h|{'fact':h['fact']|{'candidate':hygiene['identity']|{'waiver_rule':'OTHER'}}},0),
           'wrong waiver declaration')

def personal():
    value=load('workspace-0.1.valid.json')
    project=value['project_id']
    value['disclosure_projections']=[load('disclosure-cases.json')['projection_cases'][0]['projection']]
    view={'v':1,'project_id':project,'public':load('url-state-1.valid.json'),
          'private_predicates':[{'kind':'favorite','values':[True]}]}
    value['saved_views']=[{'view_id':value['workspace_id'],'entity_revision':value['workspace_revision'],
                           'name':'Local review','criteria':view}]
    expected='state=%7B%22facets%22%3A%5B%5D%2C%22query%22%3A%22motor%20speed%22%2C%22scope%22%3A%22all%22%2C%22sort%22%3A%7B%22direction%22%3A%22desc%22%2C%22field%22%3A%22relevance%22%7D%2C%22v%22%3A1%2C%22view%22%3A%22catalogue%22%7D'
    schema('workspace-0.1',value)
    encoded=canonical(load('workspace-backup-0.1.valid.json')|{'payload':value})
    restored=json.loads(encoded)
    schema('workspace-backup-0.1',restored)
    exchange(restored)
    state=restored['payload']['saved_views'][0]['criteria']
    assert state==view and 'state='+quote(canonical(state['public'])[:-1],safe='')==expected
    broken=deepcopy(value)
    broken['saved_views'][0]['criteria']['private_predicates']=[{'kind':'list','list_id':value['workspace_id'],'values':[True]}]
    schema('workspace-0.1',broken)
    reject(lambda:workspace(broken),'private reference absent')
    p=value['disclosure_projections'][0]
    partial={'projection_id':p['projection_id'],'basis':'partial_context','projection_fingerprint':p['projection_fingerprint']}
    value['responses'][0]['projection']=partial
    workspace(value)
    for mutation in ('wrong-original','wrong-fingerprint','self','cycle','wrong-review','late-projection'):
        wrong=deepcopy(value)
        r=wrong['responses'][0]
        if mutation in ('wrong-original','late-projection'):
            r['original']['contribution_revision_id']=p['projection_id']
            if mutation=='late-projection':
                before=deepcopy(wrong)
                before['disclosure_projections']=[]
                workspace(before)
                before_bytes=canonical(before)
                reject(lambda:workspace(wrong),mutation)
                assert canonical(before)==before_bytes
        if mutation=='wrong-fingerprint':
            r['projection']['projection_fingerprint']='0'*64
        if mutation=='self':
            r['previous_response_id']=r['response_id']
        if mutation=='cycle':
            r['previous_response_id']=p['projection_id']
            other=deepcopy(r)|{'response_id':p['projection_id'],'previous_response_id':r['response_id']}
            wrong['responses'].append(other)
        if mutation=='wrong-review':
            r['review_id']=p['projection_id']
            wrong['review_records']=[{'review_id':p['projection_id'],'original':r['original'],'reviewer':'Different'}]
        reject(lambda:workspace(wrong),mutation)
    standalone=load('feedback-response-0.1.valid.json')
    r=standalone['payload']['responses'][0]
    r['previous_response_id']=r['response_id']
    schema('feedback-response-0.1',standalone)
    reject(lambda:exchange(standalone),'standalone self predecessor')
    print('Private wrapper, exact share URL, response identity and late contradictions matched')

if __name__=='__main__':
    print(build_cases(),'terminal, repeated result and transport/payload controls')
    scopes()
    print('Selected ordinal/digest, forge, changed detail, lifecycle and hygiene controls matched')
    personal()
