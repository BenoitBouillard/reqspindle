"""Seed the two-block static fixture for M3.3 F-01 / RSP-TST-320/321/323."""
from pathlib import Path
import shutil
import subprocess
import sys


def create(root):
    shutil.copytree(Path(__file__).resolve().parents[1] / 'examples/minimal', root)
    path = root / 'artifacts/health-check.md'
    path.write_text(path.read_text() + '\n```mermaid\nflowchart LR\n A[Visible] --> B[Tests]\n```\n\n'
                    + '\n\n'.join('Spacer paragraph.' for _ in range(100))
                    + '\n\n```mermaid\nflowchart LR\n A[Deferred] --> B[Tests]\n```\n')
    for args in (
        ('init', '-q'), ('add', '.'),
        ('-c', 'user.name=ReqSpindle Tests', '-c', 'user.email=tests@example.invalid',
         '-c', 'commit.gpgsign=false', 'commit', '-qm', 'BFCache fixture'),
    ):
        subprocess.run(['git', '-C', str(root), *args], check=True)


if __name__ == '__main__':
    create(Path(sys.argv[1]))
