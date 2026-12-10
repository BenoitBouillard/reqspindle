"""Round-one oversized row probe using a released, installed M2 wheel."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from disclosure_probe import canonical
from semantic_contracts import schema,sha

PART=1048576
MAX=64*PART

def assembly(row,generation,key):
    assert 16*PART<len(row)<=MAX
    parts=[]
    paths={}
    whole=sha(row)
    for i,offset in enumerate(range(0,len(row),PART)):
        content=row[offset:offset+PART]
        path=f'parts/{generation}/{whole}/{i:02}.bin'
        parts.append({'ordinal':i,'offset':offset,'size':len(content),'path':path,'sha256':sha(content)})
        paths[path]=content
    return {'schema_version':'0.1','kind':'assembly','generation_id':generation,
            'record_key':key,'row_kind':'artifact','row_size':len(row),'row_sha256':whole,
            'part_count':len(parts),'parts':parts},paths

def verify(d,files,generation,key):
    schema('portal-data-0.1',d)
    if d['generation_id']!=generation or d['record_key']!=key:
        raise ValueError('link')
    if d['part_count']!=len(d['parts']) or d['part_count']!=(d['row_size']+PART-1)//PART:
        raise ValueError('count')
    ordered=[]
    for i,part in enumerate(d['parts']):
        offset=i*PART
        want=f"parts/{generation}/{d['row_sha256']}/{i:02}.bin"
        b=files.get(want,b'')
        if (part['ordinal'],part['offset'],part['size'],part['path'],part['sha256'])!=(
                i,offset,min(PART,d['row_size']-offset),want,sha(b)) or len(b)!=part['size']:
            raise ValueError('part')
        ordered.append(b)
    raw=b''.join(ordered)
    if sha(raw)!=d['row_sha256']:
        raise ValueError('full digest')
    row=json.loads(raw)
    schema('portal-data-0.1',row)
    if (row['generation_id'],row['kind'],len(row['records']),row['records'][0]['record']['id'])!=(
          generation,d['row_kind'],1,key):
        raise ValueError('row binding')
    if canonical(row)!=raw:
        raise ValueError('wire')
    return raw

def run(cli,output):
    with tempfile.TemporaryDirectory(prefix='m3-row-') as tmp:
        base=Path(tmp)/'inputs'
        subprocess.run([sys.executable,str(Path(__file__).with_name('acceptance_inputs.py')),str(base)],check=True)
        project=base/'large-row'
        for args in (['init','-q'],['add','.'],['-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','Large row']):
            subprocess.run(['git','-C',str(project),*args],check=True)
        r=subprocess.run([cli,'validate','--project',str(project),'--format','json'],check=True,capture_output=True)
        evaluation=json.loads(r.stdout)
        record=evaluation['graph']['artifacts'][0]
        key=record['record']['id']
        generation='a'*64
        sample={'schema_version':'0.1','kind':'artifact','generation_id':generation,'records':[record]}
        raw=canonical(sample)
        assert len(raw)>16*PART and evaluation['summary']['errors']==0
        d,files=assembly(raw,generation,key)
        assert verify(d,files,generation,key)==raw
        sub=next(iter(files))
        cases=[(d,{k:v for k,v in files.items() if k!=sub},generation),
               (d,files|{sub:b'Q'+files[sub][1:]},generation),(d,files,'b'*64),
               (d|{'parts':list(reversed(d['parts']))},files,generation),
               (d|{'row_sha256':'b'*64},files,generation)]
        for descriptor,parts,gen in cases:
            try: verify(descriptor,parts,gen,key)
            except ValueError: pass
            else: raise AssertionError('assembly mutation accepted')
        output.mkdir()
        (output/'descriptor.json').write_bytes(canonical(d))
        for name,content in files.items():
            dest=output/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(content)
        print('M2 exit',r.returncode,'artifact canonical bytes',len(canonical(record['record'])),
              'logical shard bytes',len(raw),'parts',len(files),'SHA-256',sha(raw),'negative mutations',len(cases))

if __name__=='__main__':
    run(sys.argv[1],Path(sys.argv[2]))
