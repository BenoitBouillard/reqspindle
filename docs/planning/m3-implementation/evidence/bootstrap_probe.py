"""Planning filesystem discovery probe on a disposable directory."""
from pathlib import Path
import tempfile

from disclosure_probe import canonical, load
from semantic_contracts import schema,sha

def name(suffix):
    return '.reqspindle-journal-'+sha('/'.join(suffix).encode())

def discover(anchor, suffix):
    for i in range(len(suffix)):
        ancestor=anchor.joinpath(*suffix[:i])
        if not ancestor.is_dir():
            break
        candidate=ancestor/name(suffix[i:])
        if candidate.is_file():
            yield candidate

record=load('managed-transaction-1.valid.json')
ident=record['root']
planned={'journal_version':1,'nonce':'12345678-0000-4000-8000-000000000311',
         'root':ident,'parent':None,'anchor':ident,
         'destination_suffix':['first','second','portal'],
         'allocations':[{'parent':ident,'temp_leaf':'tmp-first','final_leaf':'first',
             'purpose':'parent','state':'intent','identity':None}],
         'active_leaf':'portal','stage_leaf':'stage','backup_leaf':'backup','association_leaf':'association',
         'previous':{'state':'absent'},'stage_identity':None,'new_manifest_digest':None,
         'old_association':None,'new_association':None,'owned_stage_entries':[],'cleanup_inventory':[],
         'created_parents':[],'phase':'staging'}
# Validate against the closed contract before deriving control names.
schema('managed-transaction-1',planned)
suffix=planned['destination_suffix']
with tempfile.TemporaryDirectory(prefix='m3-anchor-') as tmp:
    root=Path(tmp)
    intent=root/name(suffix)
    with intent.open('xb') as stream:
        stream.write(canonical(planned))
    assert list(discover(root,suffix))==[intent]
    (root/'first'/'second').mkdir(parents=True)
    assert list(discover(root,suffix))==[intent]
    another=root/'first'/name(suffix[1:])
    another.write_bytes(canonical(planned))
    assert len(list(discover(root,suffix)))==2  # A production replay would deny ambiguous discovery.
print('Stable ancestor anchor found before and after parent creation; duplicate discovery is observable')
