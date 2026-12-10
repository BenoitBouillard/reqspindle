"""Planning oracle for revision-, wheel- and observation-bound acceptance receipts."""
from collections import defaultdict
import re

from disclosure_probe import canonical, digest
from semantic_contracts import sha

BINDING_LENGTHS = {
    'candidate_commit':40,
    'candidate_tree':40,
    'wheel_sha256':64,
    'fixture_sha256':64,
    'environment_sha256':64,
}
STATUSES = {'PASS','FAIL','SKIP','ERROR'}


def gate(obligations, receipts, evidence_bytes):
    """Check selected runs for one evidence set. Missing or conflicting results block rollup."""
    by_id=defaultdict(list)
    for receipt in receipts:
        by_id[receipt.get('id')].append(receipt)
    results={}
    for id_, obligation in obligations.items():
        required=obligation['binding']
        assert set(required)==BINDING_LENGTHS.keys()
        assert all(re.fullmatch(f'[0-9a-f]{{{width}}}',required[k]) for k,width in BINDING_LENGTHS.items())
        expected=obligation['expected']
        oracle_sha256=digest(expected)
        matching=[r for r in by_id[id_] if r.get('binding')==required and r.get('oracle_sha256')==oracle_sha256]
        if not matching:
            results[id_]='NOT_RUN'
            continue
        signatures=set()
        for r in matching:
            if r.get('status') not in STATUSES or 'actual' not in r:
                results[id_]='ERROR'
                break
            try:
                actual=canonical(r['actual'])
            except (TypeError, ValueError):
                results[id_]='ERROR'
                break
            observed_sha256=sha(actual)
            supplied=evidence_bytes.get(observed_sha256)
            if r.get('actual_sha256')!=observed_sha256 or supplied!=actual:
                results[id_]='ERROR'
                break
            signatures.add((r['status'],actual))
        else:
            if len(signatures)!=1:
                results[id_]='ERROR'
            else:
                status,actual=signatures.pop()
                results[id_]='FAIL' if status=='PASS' and actual!=canonical(expected) else status
    return all(v=='PASS' for v in results.values()),results


def main():
    binding={key:format(i+1,'x')*n for i,(key,n) in enumerate(BINDING_LENGTHS.items())}
    ids=('manual-review','physical-device','automated-ci')
    expected={'outcome':'observed','count':3}
    different={'outcome':'observed','count':4}
    obligations={i:{'expected':expected,'binding':binding} for i in ids}
    evidence={digest(a):canonical(a) for a in (expected,different)}
    receipts=[dict(id=i,status='PASS',binding=binding,oracle_sha256=digest(expected),
                   actual=expected,actual_sha256=digest(expected)) for i in ids]
    assert gate(obligations,receipts,evidence)==(True,dict.fromkeys(ids,'PASS'))
    assert gate(obligations,receipts+[receipts[0].copy()],evidence)[0]
    controls=0
    for pos,r in enumerate(receipts):
        rest=receipts[:pos]+receipts[pos+1:]
        assert gate(obligations,rest,evidence)[1][r['id']]=='NOT_RUN'
        controls+=1
        for key,width in BINDING_LENGTHS.items():
            mismatched=r|{'binding':binding|{key:'a'*width}}
            assert gate(obligations,rest+[mismatched],evidence)[1][r['id']]=='NOT_RUN',key
            controls+=1
        stale=r|{'oracle_sha256':digest(different)}
        assert gate(obligations,rest+[stale],evidence)[1][r['id']]=='NOT_RUN'
        controls+=1
        for status in ('FAIL','ERROR','SKIP'):
            assert gate(obligations,rest+[r|{'status':status}],evidence)[1][r['id']]==status
            controls+=1
        contradictory=r|{'actual':different,'actual_sha256':digest(different)}
        assert gate(obligations,receipts+[contradictory],evidence)[1][r['id']]=='ERROR'
        assert gate(obligations,rest+[contradictory],evidence)[1][r['id']]=='FAIL'
        assert gate(obligations,receipts,evidence|{digest(expected):b'tampered'})[1][r['id']]=='ERROR'
        assert gate(obligations,rest+[r|{'actual_sha256':digest(different)}],evidence)[1][r['id']]=='ERROR'
        assert gate(obligations,receipts,{})[1][r['id']]=='ERROR'
        controls+=5
    print(f'{controls} receipt negatives matched, including wrong wheel and independent contradictory PASS receipts')
    print('Exact matching evidence and byte-identical receipt replay passed; all receipts are synthetic planning controls')


if __name__=='__main__':
    main()
