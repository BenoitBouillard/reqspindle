"""Disposable selected-snapshot and POSIX write seam probes. Run on Linux."""

import argparse
import os
from pathlib import Path
import resource
import subprocess
import tempfile
import time

import yaml


ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0',
           GIT_ALLOW_PROTOCOL='', GIT_NO_REPLACE_OBJECTS='1', LC_ALL='C')


def git(root, *args, data=None, check=True, env=ENV):
    return subprocess.run(['git', '-C', str(root), *args], input=data, env=env,
                          capture_output=True, check=check)


def make(root, depth, snapshots, aliases):
    git(root, 'init', '-q', '-b', 'main')
    git(root, 'config', 'user.name', 'Fixture')
    git(root, 'config', 'user.email', 'fixture@example.invalid')
    lines = ['blob', 'mark :1', 'data 8', 'root/*.y', 'blob', 'mark :2',
             'data 7', 'alt/*.y', 'blob', 'mark :3', 'data 8', 'id: 9000']
    for i in range(1, depth + snapshots):
        name = 'main' if i <= depth else f'sample-{i}'
        directory = 'alt' if i % 2 else 'root'
        lines += ['blob', f'mark :{2*i+4}', f'data {len(str(i))+4}', f'id: {i}',
                  f'commit refs/heads/{name}', f'mark :{2*i+5}',
                  f'committer Fixture <fixture@example.invalid> {1700000000+i} +0000',
                  'data 1', 'x', 'deleteall',
                  f'M 100644 :{2 if i % 2 else 1} reqspindle.yaml',
                  f'M 100644 :{2*i+4} {directory}/sample.y',
                  f'M 100644 :3 {"root" if directory == "alt" else "alt"}/ineligible.y', '']
    for i in range(aliases):
        lines += [f'reset refs/remotes/origin/alias-{i}', f'from :{2*depth+5}', '']
    git(root, 'fast-import', '--quiet', data=('\n'.join(lines)+'\n').encode())
    # Fixture construction check only, outside measured inspection.
    assert int(git(root, 'rev-list', '--count', 'refs/heads/main').stdout) == depth


def observed(root):
    refs = git(root, 'for-each-ref', '--sort=refname',
               '--format=%(refname)%00%(objectname)%00%(symref)',
               'refs/heads', 'refs/remotes', 'refs/tags').stdout
    head = (root / '.git/HEAD').read_bytes()
    return refs, head


def inspect(root, bounds=(4096, 1024, 100000, 50000), *, before_recheck=None):
    ref_cap, snapshot_cap, reads_cap, files_cap = bounds
    started = time.perf_counter()
    raw, head = observed(root)
    refs = raw.splitlines()
    reads = files = 0
    if len(refs) > ref_cap:
        return 'REF_LIMIT', len(refs)
    # The scale fixture contains direct branch/remote commit refs only.
    commits = {line.split(b'\0')[1].decode() for line in refs}
    if not head.startswith(b'ref: '):
        commits.add(head.strip().decode())
    if len(commits) > snapshot_cap:
        return 'SNAPSHOT_LIMIT', len(commits)
    highest = skipped = 0
    for oid in sorted(commits):
        reads += 1
        if reads > reads_cap:
            return 'OBJECT_LIMIT', reads
        tree = git(root, 'ls-tree', '-r', '-z', oid, check=False)
        if tree.returncode:
            return 'OBJECT_MISSING', 'tree'
        entries = {}
        for entry in tree.stdout.split(b'\0')[:-1]:
            info, path = entry.split(b'\t', 1)
            entries[path.decode()] = info.split()[-1].decode()
        if 'reqspindle.yaml' not in entries:
            skipped += 1
            continue
        reads += 1
        if reads > reads_cap:
            return 'OBJECT_LIMIT', reads
        cfg = git(root, 'cat-file', 'blob', entries['reqspindle.yaml'], check=False)
        if cfg.returncode:
            return 'OBJECT_MISSING', 'config'
        pattern = cfg.stdout.decode().split('/')[0] + '/'
        for path, blob in entries.items():
            if not path.startswith(pattern):
                continue
            files += 1
            if files > files_cap:
                return 'ARTIFACT_LIMIT', files
            reads += 1
            if reads > reads_cap:
                return 'OBJECT_LIMIT', reads
            artifact = git(root, 'cat-file', 'blob', blob, check=False)
            if artifact.returncode:
                return 'OBJECT_MISSING', 'artifact'
            highest = max(highest, yaml.safe_load(artifact.stdout)['id'])
    if before_recheck is not None:
        before_recheck()
    if observed(root) != (raw, head):
        return 'OBSERVED_STATE_CHANGED', None
    return ('OK', len(refs), len(commits), reads, files, skipped, highest,
            round(time.perf_counter() - started, 4), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def write_probe(root):
    root.mkdir()
    (root/'managed').mkdir()
    (root/'outside').mkdir()
    fd = os.open(root/'managed', os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        guide = root/'managed/guide'
        guide.write_bytes(b'old')
        os.link(guide, root/'outside/shared')
        with open(root/'managed/staged', 'xb') as stream:
            stream.write(b'new')
        os.replace('staged', 'guide', src_dir_fd=fd, dst_dir_fd=fd)
        assert guide.read_bytes() == b'new' and (root/'outside/shared').read_bytes() == b'old'
        try:
            os.open('guide', os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=fd)
        except FileExistsError:
            pass
        else:
            raise AssertionError('occupied destination accepted')
        manifest = root/'managed/manifest'
        manifest.write_bytes(b'old fingerprint')
        baseline = (guide.read_bytes(), manifest.read_bytes())
        for changed in (guide, manifest):
            changed.write_bytes(b'external change')
            assert (guide.read_bytes(), manifest.read_bytes()) != baseline
            assert changed.read_bytes() == b'external change'
            guide.write_bytes(baseline[0]); manifest.write_bytes(baseline[1])
        (root/'managed').rename(root/'relocated')
        (root/'managed').symlink_to(root/'outside', target_is_directory=True)
        before = os.fstat(fd)
        try:
            os.open(root/'managed', os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError:
            assert (root/'relocated').stat().st_ino == before.st_ino
        else:
            raise AssertionError('redirect accepted')
        assert set(p.name for p in (root/'outside').iterdir()) == {'shared'}
        print('writes: no-clobber, hard-link isolation, guide/manifest recheck, ancestor redirect controls OK')
    finally:
        os.close(fd)


def missing_probe(root):
    git(root, 'init', '-qb', 'main')
    for path, data in [('reqspindle.yaml', 'root/*.y'), ('root/sample.y', 'id: 17')]:
        file = root/path
        file.parent.mkdir(exist_ok=True)
        file.write_text(data)
    git(root, 'add', '.')
    git(root, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'one')
    oid = git(root, 'rev-parse', 'HEAD:root/sample.y').stdout.decode().strip()
    (root/'.git/objects'/oid[:2]/oid[2:]).unlink()
    marker = root/'transport-attempt'
    script = root/'tripwire.sh'
    script.write_text(f'#!/bin/sh\ntouch "{marker}"\nexit 1\n')
    script.chmod(0o700)
    git(root, 'config', 'remote.origin.url', f'ext::{script}')
    git(root, 'config', 'remote.origin.promisor', 'true')
    # Positive control permits the fixture's ext transport only.
    control = dict(ENV, GIT_NO_LAZY_FETCH='0', GIT_ALLOW_PROTOCOL='ext')
    assert git(root, 'cat-file', 'blob', oid, check=False, env=control).returncode
    assert marker.exists()
    marker.unlink()
    no_lazy = dict(ENV, GIT_ALLOW_PROTOCOL='ext')
    assert git(root, 'cat-file', 'blob', oid, check=False, env=no_lazy).returncode
    assert not marker.exists()
    with_transport_denied = dict(ENV, GIT_NO_LAZY_FETCH='0')
    assert git(root, 'cat-file', 'blob', oid, check=False, env=with_transport_denied).returncode
    assert not marker.exists()
    first = inspect(root)
    assert first == inspect(root) == ('OBJECT_MISSING', 'artifact')
    assert not marker.exists()
    print('promisor positive control invoked transport; lazy-fetch suppression and protocol denial independently blocked it;', first)


def recheck_probe(root):
    root.mkdir()
    make(root, 1, 2, 0)
    first = git(root, 'rev-parse', 'main').stdout
    second = git(root, 'rev-parse', 'sample-2').stdout
    head = root / '.git/HEAD'
    head.write_bytes(first)
    result = inspect(root, before_recheck=lambda: head.write_bytes(second))
    assert result == ('OBSERVED_STATE_CHANGED', None)
    result = inspect(root, before_recheck=lambda: git(root, 'branch', 'added', 'main'))
    assert result == ('OBSERVED_STATE_CHANGED', None)
    print('recheck: detached HEAD moved across already selected commits and required ref added; both refused')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('case', choices=['scale', 'safety'])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='rsp-m32-') as tmp:
        base = Path(tmp)
        if args.case == 'safety':
            (base / "missing").mkdir()
            missing_probe(base / "missing")
            write_probe(base/'writes')
            recheck_probe(base/'recheck')
            return
        for depth, snapshots, aliases in [(1, 1, 0), (10001, 1, 0), (1, 1, 4000), (1, 128, 0), (1, 1024, 0)]:
            root = base/f'{depth}-{snapshots}-{aliases}'
            root.mkdir()
            make(root, depth, snapshots, aliases)
            for run in range(3):
                result = inspect(root)
                assert result[:7] == ('OK', aliases+snapshots, snapshots, snapshots*3, snapshots, 0, depth+snapshots-1)
                print(depth, snapshots, aliases, run + 1, result, flush=True)
            if snapshots == 1024:
                for bounds, reason in [((1,1024,100000,50000),'REF_LIMIT'),
                                       ((4096,1,100000,50000),'SNAPSHOT_LIMIT'),
                                       ((4096,1024,2,50000),'OBJECT_LIMIT'),
                                       ((4096,1024,100000,1),'ARTIFACT_LIMIT')]:
                    result = inspect(root, bounds)
                    assert result[0] == reason and result == inspect(root, bounds)
                    print('limit', result)
            if depth > 1:
                shallow = base/'shallow'
                git(base, 'clone', '-q', '--no-checkout', '--depth=1', root.as_uri(), str(shallow), env=dict(ENV, GIT_ALLOW_PROTOCOL="file"))
                result = inspect(shallow)
                assert result[:7] == ('OK', 3, 1, 3, 1, 0, depth)
                print('shallow', git(shallow, 'rev-parse', '--is-shallow-repository').stdout.strip(), result)


if __name__ == '__main__':
    main()
