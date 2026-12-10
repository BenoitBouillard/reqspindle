"""Cross-check literal canonical/facet planning vectors without M3 product code."""
import hashlib
import itertools
import json
from pathlib import Path

fixtures=Path(__file__).resolve().parents[1]/'fixtures'
vectors=json.loads((fixtures/'canonical-vectors.json').read_bytes())
for vector in vectors:
    if 'value' in vector:
        encoded=json.dumps(vector['value'],sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n'
        assert encoded==vector['canonical_utf8'], vector['name']
    else:
        encoded=vector['raw_utf8']
    assert hashlib.sha256(encoded.encode('utf-8')).hexdigest()==vector['expected_sha256'],vector['name']
    print(vector['name'],vector['expected_sha256'])
facets=json.loads((fixtures/'facet-vectors.json').read_bytes())
states=facets['order']
for a,b in itertools.product(states,repeat=2):
    i,j=states.index(a),states.index(b)
    assert facets['or'][i][j]==next(s for s in 'MXUNA' if s in (a,b))
    assert facets['and'][i][j]==next(s for s in 'NXUAM' if s in (a,b))
assert dict(zip(states,facets['not'])) == {'M':'N','N':'M','U':'U','X':'X','A':'A'}
print('55 individual two-input OR, AND and NOT observations consistent')
