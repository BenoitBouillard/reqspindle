"""Planning reproducer for fully rebound but semantically impossible D52 delivery."""
from copy import deepcopy

from disclosure_probe import canonical, digest, load
from semantic_contracts import build, manifest, portal_data, proof_fixture, schema, sha, verify_delivery


def candidate(changes):
    result = load('build-result-0.1.valid.json')
    result['validation'].update(changes)
    proof, bootstrap, m, files = proof_fixture(changes)
    result['generation']['manifest_digest'] = sha(canonical(m))
    result['generation']['content_fingerprint'] = m['content_fingerprint']
    for name,value in [('build-result-0.1',result),('identities-1',proof),
                       ('portal-data-0.1',bootstrap),('portal-manifest-0.1',m)]:
        schema(name,value)
    portal_data(bootstrap,proof)
    manifest(m,proof,files)
    assert proof['input']['facts']['validation'] == bootstrap['facts']['validation'] == result['validation']
    assert m['generation_id']==digest(proof)
    return result, 0, canonical(m), m, proof, files


def main():
    verify_delivery(*candidate({}))
    for field,values in {
        'integrity': ('invalid','valid',None),
        'policy_compliance': ('compliant','compliant_with_waivers','non_compliant',None),
    }.items():
        for value in values:
            attempt = candidate({field:value})
            try:
                verify_delivery(*attempt)
            except ValueError as exc:
                assert str(exc)=='d52-lanes',(field,value,str(exc))
            else:
                raise AssertionError((field,value,'false delivery accepted'))
            print(f'{field}={value!r} rejected by D52 semantic lane with all artifacts and digests rebound')
    # A verified stage whose activation subsequently failed carries the same established D52 facts.
    baseline=deepcopy(candidate({})[0])
    baseline.update(status='failure',exit_code=2)
    baseline['destination'].update(state='restored',active_generation_verified=False)
    baseline['stages']['activation']='failed'
    baseline['publication'].update(eligible=False,reasons=['BUILD_FAILURE','NO_VERIFIED_ACTIVATION'])
    build(baseline)
    invalid=deepcopy(baseline)
    invalid['validation']['integrity']='invalid'
    try:
        build(invalid)
    except ValueError as exc:
        assert str(exc)=='d52-lanes'
    else:
        raise AssertionError('staged D52 rollback lane accepted false facts')
    print('Known D52 control and post-staging rollback control accepted; eight impossible fact cases rejected')


if __name__=='__main__':
    main()
