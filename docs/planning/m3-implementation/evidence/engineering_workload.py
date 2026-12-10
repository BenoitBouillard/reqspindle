"""Generate deterministic M3 planning workloads using the released M2 artifact envelope."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path

COUNTS = {'S': 100, 'M': 1000, 'L': 10000, 'T': 50000}

def records(n):
    components = n // 5
    for i in range(1, components + 1):
        yield {'id': f'EX-CMP-{i:03d}', 'type': 'component', 'title': f'Component {i}', 'status': 'draft', 'description': 'Synthetic component.'}
    for i in range(1, 4 * components + 1):
        m = (4 if i <= 60 else 3) if n == 100 else (7 if i <= components else 6)
        relationships = [{'type': 'allocated_to', 'target': f'EX-CMP-{(i-1+j)%components+1:03d}'} for j in range(m)]
        yield {'id': f'EX-REQ-{i:03d}', 'type': 'requirement', 'title': 'Motor speed' if i % 3 == 0 else f'Sensor {i}',
               'status': 'draft', 'description': 'Synthetic requirement.', 'milestone': 'M3', 'tags': ['motor' if i % 2 == 0 else 'power'],
               'relationships': relationships}

def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()

def main():
    parser = ArgumentParser()
    parser.add_argument('label', choices=COUNTS)
    parser.add_argument('directory',type=Path)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=False, parents=True)
    (args.directory/'artifacts').mkdir()
    config={'config_version':'0.2','project':'Planning workload',
            'sources':[{'key':'workload','path':'.','namespaces':['EX'],'include':['artifacts/*.yaml']}]}
    (args.directory/'reqspindle.yaml').write_bytes(canonical(config))
    data=list(records(COUNTS[args.label]))
    for off in range(0,len(data),100):
        p=args.directory/'artifacts'/f'{off//100+1:04d}.yaml'
        p.write_bytes(canonical({'schema_version':'0.1','artifacts':data[off:off+100]}))
    inventory=[{'path':p.relative_to(args.directory).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
               for p in sorted(args.directory.rglob('*.yaml'))]
    raw={'label':args.label,'artifacts':len(data),
         'edges':sum(len(v.get('relationships', [])) for v in data),'files':inventory,
         'query_expected': sorted(v['id'] for v in data if v['type']=='requirement' and v['title']=='Motor speed')}
    print(json.dumps(raw,indent=2))

if __name__ == '__main__':
    main()
