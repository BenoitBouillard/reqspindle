"""Materialize reusable future acceptance inputs in a caller-supplied empty directory."""
from argparse import ArgumentParser
import base64
from copy import deepcopy
import json
from pathlib import Path
import shutil

from disclosure_probe import FIXTURES, ROOT, canonical, load

REPO = ROOT.parents[2]

def edge(kind, dest):
    return {'type':kind,'target':dest}

def record(id_, type_, title, status='draft', **extra):
    return {'id':id_,'type':type_,'title':title,'status':status,'description':title} | extra

def write_project(path, records, config=None):
    path.mkdir()
    (path/'docs').mkdir()
    common=load('project-config-0.3.valid.json')
    common.pop('portal',None)
    common['config_version']='0.2'
    if config is not None:
        common=config
    yaml_records = []
    for item in records:
        if 'body' not in item:
            yaml_records.append(item)
            continue
        document = {'schema_version':'0.1','artifacts':[{k:v for k,v in item.items() if k!='body'}]}
        md = b'---\n' + canonical(document) + b'---\n' + item['body'].encode() + b'\n'
        (path/'docs'/f"{item['id']}.md").write_bytes(md)
        if 'docs/*.md' not in common['sources'][0]['include']:
            common['sources'][0]['include'].append('docs/*.md')
    (path/'reqspindle.yaml').write_bytes(canonical(common))
    if yaml_records:
        (path/'docs'/'records.yaml').write_bytes(canonical({'schema_version':'0.1','artifacts':yaml_records}))

def main():
    parser=ArgumentParser()
    parser.add_argument('destination',type=Path)
    folder=parser.parse_args().destination
    folder.mkdir()
    scaffold=record('EX-REQ-001','requirement','Motor speed', description='Ready')
    test=record('EX-TST-001','test_case','Readiness test',method='manual',level='system',
                steps=['Connect','Read'],expected=['Ready'],relationships=[edge('verifies',scaffold['id'])])
    test2=record('EX-TST-002','test_case','Automated test',method='automated',level='system',
                 steps=['Read'],expected=['OK'],relationships=[edge('verifies','EX-REQ-002')])
    exe=record('EX-EXE-001','test_execution','Synthetic execution',outcome='pass',
               executed_at='2026-01-01T00:00:00Z',configuration={'software':[{'key':'example','commit':'1'*40}]},
               test_definition_commit='2'*40,evidence='https://example.invalid/evidence/1',
               relationships=[edge('executes',test['id'])])
    write_project(folder/'execution',[scaffold,test,exe])
    shutil.copytree(REPO/'examples/all-types',folder/'all-types')
    write_project(folder/'minimal',[scaffold])
    definitions=[('EX-REQ-001','Motor speed','approved',['motor'],'Ready',None),
                 ('EX-REQ-002','Motor speed','draft',['power'],'Ready',None),
                 ('EX-REQ-003','Speed','approved',['other'],'Straße',None),
                 ('EX-REQ-004','Sensor','draft',['motor'],'Ready','speed'),
                 ('EX-REQ-005','Sensor 5','approved',['other'],'motor',None)]
    rows=[]
    for id_,title,status,tags,description,body in definitions:
        row=record(id_,'requirement',title,status,tags=tags,description=description)
        if body is not None:
            row['body']=body
        rows.append(row)
    controller=record('EX-CMP-001','component','Motor speed',description='Controller rareword')
    rows[0]['relationships']=[edge('allocated_to',controller['id'])]
    write_project(folder/'catalogue',rows+[controller,test,test2,exe])
    ident={k:f'EX-REQ-{i:03d}' for i,k in enumerate('ABCDEFR',1)}
    variants={'diamond':{'D':['B','C'],'B':['A'],'C':['A']},
              'hierarchy':{'E':['D'],'D':['B','C'],'B':['R'],'C':['R']},
              'cycle-presentation-only':{'A':['B'],'B':['C'],'C':['A'],'D':['C']}}
    for name, adjacency in variants.items():
        labels=set(adjacency).union(*(set(v) for v in adjacency.values()))
        g=[record(ident[label],'requirement',{'B':'Alpha','C':'Beta'}.get(label,label),
                  relationships=[edge('derives_from',ident[to]) for to in adjacency.get(label,[])])
           for label in sorted(labels)]
        if name.endswith('only'):
            (folder/(name+'.json')).write_bytes(canonical(g))
        else:
            write_project(folder/name,g)
    # Round-one criterion controls are independent of the shared catalogue.
    actor=record('EX-ACT-001','actor','Reviewer actor')
    a=record(ident['A'],'requirement','A','approved')
    b=record(ident['B'],'requirement','Alpha','approved',relationships=[edge('derives_from',ident['A'])])
    c=record(ident['C'],'requirement','Beta',relationships=[edge('derives_from',ident['A'])])
    write_project(folder/'r2-15-counts',[a,b,c,actor])
    write_project(folder/'r2-23-relations',[a,b,test])
    write_project(folder/'r2-24-relations',[a,b,c,test])
    choices=[('Motor','approved','motor'),('Motor','approved','power'),('Motor','draft','motor'),
             ('Sensor','approved','power'),('Motor','approved','other')]
    write_project(folder/'r2-19-facets',[record(f'EX-REQ-{i:03d}','requirement',title,status,tags=[tag])
             for i,(title,status,tag) in enumerate(choices,1)])
    write_project(folder/'r2-25-canonical-diamond',[
        record(ident['A'],'requirement','A',relationships=[edge('derives_from',ident['B']),edge('derives_from',ident['C'])]),
        record(ident['B'],'requirement','B',relationships=[edge('derives_from',ident['D'])]),
        record(ident['C'],'requirement','C',relationships=[edge('derives_from',ident['D'])]),
        record(ident['D'],'requirement','D')])
    write_project(folder/'r2-39-scope',[record(ident['A'],'requirement','A','approved',
        relationships=[edge('addresses','EX-UC-001')]),record('EX-UC-001','use_case','Scope')])
    write_project(folder/'large-row',[scaffold|{'body':'\x01'*(3*1024**2)}])
    d52=deepcopy(load('project-config-0.3.valid.json'))
    d52.setdefault('portal',{}).setdefault('publication',{})['policy']='diagnostic_allowed'
    d52['portal']['publication']['require_clean']=False
    d52['policies']={'UNKNOWN_POLICY':{'severity':'error'}}
    write_project(folder/'d52',[scaffold],d52)
    configbase=load('project-config-0.3.valid.json')
    for version in ('0.1','0.2','0.3','0.4'):
        variant=deepcopy(configbase)
        variant.pop('portal',None)
        variant['config_version']=version
        write_project(folder/('config-'+version),[scaffold],variant)
    malformed={'yaml':b'a: [\n','duplicate':b'project: A\nproject: B\n',
               'missing-project':canonical({k:v for k,v in configbase.items() if k!='project'}),
               'scalar-sources':canonical(configbase|{'sources':5}),
               'scalar-portal':canonical(configbase|{'portal':5})}
    for key, raw in malformed.items():
        write_project(folder/key,[scaffold])
        (folder/key/'reqspindle.yaml').write_bytes(raw)
    write_project(folder/'config-absent',[scaffold])
    (folder/'config-absent'/'reqspindle.yaml').unlink()
    media=folder/'media'
    write_project(media,[scaffold],configbase)
    blob=base64.b64decode(load('supplemental-resources-0.1.valid.json')['resources'][0]['bytes_base64'])
    (media/'assets').mkdir()
    for name, content in [('square.png',blob),('sibling.png',blob),('malformed.png',b'not PNG\n')]:
        (media/'assets'/name).write_bytes(content)
    print(f'{len(list(folder.iterdir()))} deterministic future acceptance fixture roots')

if __name__=='__main__':
    main()
