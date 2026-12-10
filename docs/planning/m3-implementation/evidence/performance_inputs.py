"""Generate exact personal workloads and prove reachable annotation limits."""
from copy import deepcopy
from pathlib import Path
import sys
from backup_limits import TOKEN
from disclosure_probe import canonical, load, digest
from semantic_contracts import schema

def uid(i):
    return f'22345678-0000-4000-8000-{i:012}'

def sample(project,i,body='A'):
    target={'type':'project','project_id':project}
    return {'annotation_id':uid(2*i+1),'entity_revision':uid(2*i+2),'author':'A',
            'annotation_type':'comment','target':target,'body':body,'state':'active',
            'original_context':{'project_id':project,'target':target,'generation_id':'0'*64}}

def envelope(ws):
    return load('workspace-backup-0.1.valid.json') | {'payload':ws}

def empty():
    workspace=load('workspace-0.1.valid.json')
    for key in ('contributions','responses','disclosure_projections','annotations'):
        workspace[key]=[]
    return workspace

def metrics(value):
    raw=canonical(value)
    level=depth=0
    tokens=TOKEN.findall(raw)
    for t in tokens:
        if t in (b'{',b'['):
            level+=1
            depth=max(depth,level)
        elif t in (b'}',b']'):
            level-=1
    assert level==0
    return (len(raw),len(tokens),depth)

def maximum_boundary():
    baseline=empty()
    project=baseline['project_id']
    start=metrics(baseline)[1]
    row_cost=metrics(sample(project,0))[1]+1
    count=(399980-start+1)//row_cost
    positive=baseline | {'annotations':[sample(project,i) for i in range(count)]}
    negative=deepcopy(positive)
    negative['annotations'].append(sample(project,count))
    schema('workspace-0.1',positive)
    assert metrics(positive)[0]<12*1024**2
    assert metrics(positive)[1]<=399980<metrics(negative)[1]
    assert len(positive['annotations'])<10000
    assert metrics(envelope(positive))[1]<=400000<metrics(envelope(negative))[1]
    # Exercise exact size/depth/token closure independently and together.
    with_depth=deepcopy(positive)
    v=0
    for _ in range(40):
        v=[v]
    with_depth['annotations'][0]['original_context']['snapshot']={
        'complete':True,'omitted':[],'fields':[{'selector':'/title','value':v}]}
    while metrics(with_depth)[1]>399980:
        with_depth['annotations'].pop()
    snapshot=with_depth['annotations'][0]['original_context']['snapshot']
    snapshot['complete']=False
    snapshot['omitted']=['/description','/status','/body','/tags']
    padding=12*1024**2-len(canonical(with_depth))
    for item in with_depth['annotations']:
        count_to_add=min(padding,65535)
        item['body']+='X'*count_to_add
        padding-=count_to_add
        if not padding:
            break
    ws_size,ws_tokens,ws_depth=metrics(with_depth)
    assert (ws_size,ws_tokens,ws_depth)==(12582912,399980,47)
    env_size,env_tokens,env_depth=metrics(envelope(with_depth))
    assert env_size-ws_size==173 and env_tokens-ws_tokens==20 and env_depth-ws_depth==1
    assert ws_size<=12*1024**2 and ws_tokens<=399980 and ws_depth<=47 and env_depth<=48
    schema('workspace-backup-0.1',envelope(with_depth))
    print('minimum-shaped annotations',count,metrics(positive),'first rejected by token cap',count+1,metrics(negative))
    deeper=deepcopy(with_depth)
    field=deeper['annotations'][0]['original_context']['snapshot']['fields'][0]
    field['value']=[field['value']]
    assert metrics(deeper)==(12582914,399982,48)
    slimmer=deepcopy(with_depth)
    slimmer['annotations'][0]['body']=slimmer['annotations'][0]['body']+'X'
    assert metrics(slimmer)==(12582913,399980,47)
    print('combined schema/lexer stress vector',metrics(with_depth),'backup',metrics(envelope(with_depth)))
    print('combined neighbor rejects: byte-only overage; depth plus token plus byte overage')

def timed_packages(out):
    manifest={}
    for name,total,count in [('medium',1048576,20),('near',12583085,193)]:
        ws=empty()
        project=ws['project_id']
        ws['annotations']=[sample(project,i) for i in range(count)]
        payload=envelope(ws)
        padding=total-len(canonical(payload))
        for a in ws['annotations']:
            fill=min(padding,65535)
            a['body']+='X'*fill
            padding-=fill
        assert padding==0 and len(canonical(payload))==total
        local=deepcopy(ws)
        for i in range(0,count,10):
            local['annotations'][i]['author']='L'
            local['annotations'][i]['entity_revision']=uid(500000+i)
        # Decide incoming for each conflict so the full resulting state is known.
        assert metrics(ws)[0]<=12*1024**2 and metrics(ws)[1]<=399980
        schema('workspace-backup-0.1',payload)
        for branch,value in [('incoming',payload),('local',local)]:
            out.joinpath(f'{name}-{branch}.json').write_bytes(canonical(value))
        manifest[name]={'incoming_sha256':digest(payload),'local_sha256':digest(local),
          'result_workspace_sha256':digest(ws),'incoming_bytes':total,'conflicts':(count+9)//10}
    out.joinpath('manifest.json').write_bytes(canonical(manifest))
    print(canonical(manifest).decode().strip())

if __name__=='__main__':
    maximum_boundary()
    if len(sys.argv)>1:
        out=Path(sys.argv[1]);out.mkdir()
        timed_packages(out)
