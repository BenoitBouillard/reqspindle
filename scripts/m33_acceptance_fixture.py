"""Committed fixtures for RSP-TST-319–324 (no production diagram execution)."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import yaml

FAMILIES = {
    "flowchart": 'flowchart LR\n A[ALL-REQ-001] --> B[Tests]',
    "sequence": 'sequenceDiagram\n Alice->>Bob: Verify\n Bob-->>Alice: Passed',
    "class": 'classDiagram\n Requirement <|-- Derived\n Requirement : +verify()',
    "state": 'stateDiagram-v2\n [*] --> Draft\n Draft --> Reviewed',
    "er": 'erDiagram\n REQUIREMENT ||--o{ TEST : verifies',
    "gantt": 'gantt\n dateFormat YYYY-MM-DD\n section Delivery\n Verify :2026-12-15, 2d',
    "pie": 'pie title Coverage\n "Verified" : 8\n "Remaining" : 2',
    "journey": 'journey\n title Review\n section Verify\n Read: 5: Owner\n Approve: 4: Owner',
    "git": 'gitGraph\n commit\n branch work\n checkout work\n commit',
    "requirement": 'requirementDiagram\n requirement test_req {\n id: 1\n text: verify\n risk: low\n verifymethod: test\n }',
    "mindmap": 'mindmap\n root((Engineering))\n  Requirements\n  Tests',
    "timeline": 'timeline\n title Delivery\n 2026 : Review : Acceptance',
    "sankey": 'sankey-beta\n Requirements,Tests,10',
    "quadrant": 'quadrantChart\n title Priorities\n x-axis Low --> High\n y-axis Low --> High\n Review: [0.6, 0.7]',
    "xy": 'xychart-beta\n x-axis [A, B, C]\n y-axis "Count" 0 --> 10\n bar [2, 5, 8]',
    "block": 'block-beta\n columns 2\n A["Requirements"] B["Tests"]\n A --> B',
    "packet": 'packet-beta\n 0-7: "Header"\n 8-15: "Data"',
    "architecture": 'architecture-beta\n service api(server)[API]\n service db(database)[Database]\n api:R -- L:db',
    "kanban": 'kanban\n todo[Todo]\n  task[Review]\n done[Done]\n  test[Verify]',
    "c4": 'C4Context\n Person(owner, "Owner", "Reviews requirements")\n System(portal, "Portal", "Engineering")\n Rel(owner, portal, "Consults")',
    "radar": 'radar-beta\n axis a["Quality"], b["Coverage"], c["Clarity"]\n curve team["Team"]{8, 7, 9}',
    "treemap": 'treemap-beta\n "Engineering"\n  "Requirements": 8\n  "Tests": 5',
}


def create(root):
    shutil.copytree(Path(__file__).resolve().parents[1] / 'examples/all-types', root)
    catalogue = root / 'artifacts/catalogue.yaml'
    data = yaml.safe_load(catalogue.read_text())
    body = '# Ordinary Markdown\n\n**Retained**\n\n```python\nprint("ordinary")\n```\n\n```mermaid\n' + FAMILIES['flowchart'] + '\n```\n'
    for row in data['artifacts']:
        row['body'] = body
    cases = dict(FAMILIES)
    cases.update({
        'large': 'flowchart TB\n A0[Top]\n' + '\n'.join(f'A{i}-->A{i+1}' for i in range(25)) + '\n A25[Bottom]',
        'multi': '\n```\n\n```mermaid\n'.join([FAMILIES['flowchart'], 'invalid diagram', FAMILIES['sequence']]),
        'invalid': 'invalid diagram',
        'image-png': 'flowchart LR\n A@{ img: "/authored.png", label: "Image", w: 60, h: 60 } --> B[Tests]',
        'image-svg': 'flowchart LR\n A@{ img: "/authored.svg", label: "Image", w: 60, h: 60 } --> B[Tests]',
        'image-external': 'flowchart LR\n A@{ img: "https://example.invalid/image.png", label: "Image", w: 60, h: 60 } --> B[Tests]',
        'links': 'flowchart LR\n A[Permitted] --> B[Prohibited]\n click A href "https://example.invalid/allowed"\n click B href "javascript:window.rspM33Executed=true"',
        'html': 'flowchart LR\n A["<script>window.rspM33Executed=true</script><img src=x onerror=window.rspM33Executed=true>"] --> B[Safe]',
        'config': '---\nconfig:\n securityLevel: loose\n maxEdges: 9999\n maxTextSize: 999999\n htmlLabels: true\n themeCSS: "body {display:none}"\n fontFamily: "Arial; color:red"\n flowchart:\n  htmlLabels: true\n---\nflowchart LR\n A["<b>Inert</b>"] --> B[Safe]',
        'css': 'stateDiagram-v2\n state "Safe" as A\n classDef red fill:red; } body { display:none } /*\n class A red',
        'edges': 'flowchart LR\n' + '\n'.join(f'A{i}-->A{i+1}' for i in range(501)),
        'raw-at': 'flowchart LR\n A-->B\n%%' + 'x' * (50000 - len('flowchart LR\n A-->B\n%%') - 1),
        'raw-over': 'flowchart LR\n A-->B\n%%' + 'x' * 50000,
        'utf16-over': 'flowchart LR\n A-->B\n%%' + '😀' * 25000,
        'offscreen': FAMILIES['flowchart'],
    })
    mapping = {}
    for number, (name, source) in enumerate(cases.items(), 100):
        id = f'ALL-REQ-{number:03}'
        mapping[name] = {'id': id, 'source': source + '\n'}
        prefix = ('\n\n'.join('Spacer paragraph.' for _ in range(100)) + '\n\n') if name == 'offscreen' else ''
        data['artifacts'].append({'id': id, 'type': 'requirement', 'status': 'draft', 'title': name, 'description': 'M3.3 diagram fixture.',
                                  'body': prefix + '```mermaid\n' + source + '\n```\n'})
    catalogue.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    subprocess.run(['git', '-C', str(root), 'add', '.'], check=True)
    subprocess.run(['git', '-C', str(root), '-c', 'user.name=ReqSpindle Tests', '-c', 'user.email=tests@example.invalid', '-c', 'commit.gpgsign=false', 'commit', '-qm', 'M3.3 fixture'], check=True)
    return mapping

if __name__ == '__main__':
    print(json.dumps(create(Path(sys.argv[1])), ensure_ascii=False))
