"""RSP-TST-319/320/322: shared Markdown, federation and build-time invariants."""
from hashlib import sha256
from html import escape
import json
import yaml

from conftest import cli, commit, git
from test_portal_build import build
from reqspindle.portal.render import render_markdown

SOURCE = 'flowchart LR\n A["<script>inert</script>"] --> B[ALL-REQ-001]\n'
BODY = '**Ordinary**\n\n```python\nprint("retained")\n```\n\n```mermaid\n' + SOURCE + '```\n'


def test_fence_is_inert_and_ordinary_markdown_preserved():
    """No syntax checking, link resolution or media collection inside Mermaid."""
    def forbidden(value):
        raise AssertionError(value)
    html = str(render_markdown(BODY, resolve_link=forbidden, resolve_image=forbidden))
    assert '<strong>Ordinary</strong>' in html
    assert '<pre><code>print(&quot;retained&quot;)\n</code></pre>' in html
    assert escape(SOURCE) in html and '<script>' not in html
    assert html.count('class="mermaid-diagram"') == 1
    assert 'class="mermaid-diagram"' not in str(render_markdown('    mermaid\n', resolve_link=forbidden, resolve_image=forbidden))


def test_all_types_yaml_markdown_and_federated_build(project_factory, tmp_path):
    project = project_factory('all-types')
    catalogue = project / 'artifacts/catalogue.yaml'
    data = yaml.safe_load(catalogue.read_text())
    for row in data['artifacts']:
        row['body'] = BODY
    # The same body path serves Markdown frontmatter records and YAML bodies.
    markdown = data['artifacts'].pop()
    authored = dict(markdown); authored.pop('body')
    (project / 'artifacts/record.md').write_text('---\n' + yaml.safe_dump({'schema_version':'0.1', 'artifacts':[authored]}) + '---\n' + BODY)
    catalogue.write_text(yaml.safe_dump(data))
    config = yaml.safe_load((project / 'reqspindle.yaml').read_text())
    config['sources'][0]['include'].append('artifacts/*.md')
    (project / 'reqspindle.yaml').write_text(yaml.safe_dump(config))
    commit(project)
    before = git(project, 'rev-parse', 'HEAD')
    for federated in (False, True):
        if federated:
            config.update(config_version='0.4', context='federated-source')
            (project / 'reqspindle.yaml').write_text(yaml.safe_dump(config)); commit(project)
            before = git(project, 'rev-parse', 'HEAD')
            integration = tmp_path / 'integration'; integration.mkdir()
            (integration / 'reqspindle.yaml').write_text(yaml.safe_dump({
                'config_version':'0.4', 'context':'federated-project', 'project':'Diagrams',
                'sources':{'all-types':'../project'},
            }))
            root = integration
        else:
            root = project
        one, two = tmp_path / f'one-{federated}', tmp_path / f'two-{federated}'
        assert build(root, one, '--require-publishable')[0] == 0
        assert build(root, two, '--require-publishable')[0] == 0
        assert {p.relative_to(one):p.read_bytes() for p in one.rglob('*') if p.is_file()} == {
            p.relative_to(two):p.read_bytes() for p in two.rglob('*') if p.is_file()}
        report = json.loads(cli(root).stdout)
        for entry in report['graph']['artifacts']:
            identity = entry['record']['id']
            page = one / ('artifacts/' + sha256(identity.encode()).hexdigest() + '.html')
            assert 'class="mermaid-diagram"' in page.read_text()
            assert escape(SOURCE) in page.read_text()
            assert '<svg id="rsp-diagram' not in page.read_text()
        assert git(project, 'rev-parse', 'HEAD') == before
        assert git(project, 'status', '--porcelain') == ''


def test_invalid_syntax_does_not_change_validation_or_gate(project_factory, tmp_path):
    project = project_factory()
    path = project / 'artifacts/health-check.md'
    path.write_text(path.read_text() + '\n```mermaid\nnot a diagram\n```\n')
    commit(project)
    assert cli(project).returncode == 0
    code, report = build(project, tmp_path / 'invalid', '--require-publishable')
    assert code == 0 and report['publication']['eligible']
