"""Planning arithmetic and byte-boundary checks using schema-valid workspaces."""
import json
import re
from disclosure_probe import canonical, load

TOKEN = re.compile(rb'"(?:[^"\\]|\\.)*"|[\[\]{}:,]|(?:true|false|null|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)')
LIMIT = 12 * 1024**2
if __name__ == '__main__':
    template = load('workspace-0.1.valid.json')
    starter = template['contributions'][0]
    workspace = template | {'contributions': [
        starter | {'contribution_revision_id': f'12345678-0000-4000-8000-{index+100:012}', 'body':'A'}
        for index in range(193)
    ]}
    capacity = LIMIT - len(canonical(workspace))
    for row in workspace['contributions']:
        size = min(capacity,65535)
        row['body']+='A'*size
        capacity-=size
    assert capacity==0
    inner = canonical(workspace)
    envelope = load('workspace-backup-0.1.valid.json') | {'payload':workspace}
    outer = canonical(envelope)
    assert len(inner)==LIMIT and len(outer) < 16*1024**2
    assert len(outer)-len(inner)==173, len(outer)-len(inner)
    assert len(TOKEN.findall(outer))-len(TOKEN.findall(inner))==20
    assert json.loads(outer)['payload']==workspace
    assert len(canonical(workspace | {'contributions':workspace['contributions'][:-1]+
        [workspace['contributions'][-1]|{'body':workspace['contributions'][-1]['body']+'a'}]}))==LIMIT+1
    over=[[0]*4 for _ in range(40000)]
    exact=json.loads(canonical(over))
    exact[0]=[0]
    exact[1][0]={}
    assert len(TOKEN.findall(canonical(over)))==400001
    assert len(TOKEN.findall(canonical({'x':exact})))==400000
    print(f'workspace {len(inner)} bytes; backup {len(outer)} bytes; envelope +{len(outer)-len(inner)} bytes, +20 tokens')
    print('exact and next JSON token/byte values verified; browser quota and restore runtime unexecuted')
