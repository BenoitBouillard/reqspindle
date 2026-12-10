"""Planning-only, offline schema fixture validation with format assertions."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

REPO = Path(__file__).resolve().parents[4]
PLAN = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads(path.read_bytes())

def main():
    released = [read(p) for p in (REPO / 'schemas').glob('*.schema.json')]
    proposals = {p.name.removesuffix('.schema.json'): read(p) for p in (PLAN/'schemas').glob('*.schema.json')}
    registry = Registry().with_resources((s['$id'],Resource.from_contents(s)) for s in released+list(proposals.values()))
    for name,schema in sorted(proposals.items()):
        Draft202012Validator.check_schema(schema)
        if name == 'shared':
            continue
        v=Draft202012Validator(schema,registry=registry,format_checker=FormatChecker())
        for suffix,expected in [('valid',True),('invalid',False)]:
            p=PLAN/'fixtures'/f'{name}.{suffix}.json'
            errs=list(v.iter_errors(read(p)))
            assert (not errs)==expected, (name,suffix,[err.message for err in errs])
            print(f'{name} {suffix}: '+('accepted' if expected else 'rejected')+
                  ('' if expected else ' by '+str(errs[0].validator)))
if __name__ == '__main__':
    main()
