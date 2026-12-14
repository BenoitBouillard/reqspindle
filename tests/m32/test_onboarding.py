"""Installed command and native write oracles for RSP-TST-200/201/202/209–211."""

from hashlib import sha256
from importlib.metadata import version
from importlib.resources import files
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig

import pytest
import yaml

from conftest import commit, git
from reqspindle import managed_files, onboarding

GUIDES = ("agent-guide.md", "engineering-guide.md", "quick-start.md")
STARTER = {
    "docs/actors": "actors.yaml", "docs/use-cases": "use-cases.yaml",
    "docs/requirements": "requirements.yaml", "docs/architecture": "components.yaml",
    "docs/decisions": "decisions.yaml", "docs/risks": "risks.yaml",
    "docs/verification": "verification.yaml", "tests": "tests.yaml", "releases": "releases.yaml",
}


def run(cwd, *args, no_git=False, expect=0, closed_stdout=False):
    executable = Path(sysconfig.get_path("scripts")) / (
        "reqspindle.exe" if os.name == "nt" else "reqspindle"
    )
    command = [str(executable), *map(str, args)]
    env = dict(os.environ, PATH="") if no_git else None
    if closed_stdout:
        read_end, write_end = os.pipe()
        os.close(read_end)
        try:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=write_end,
                                    stderr=subprocess.PIPE)
        finally:
            os.close(write_end)
    else:
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True)
    assert result.returncode == expect, (result.args, result.stdout, result.stderr)
    return result


def inventory(root):
    return {path.relative_to(root).as_posix(): (path.stat().st_ino, sha256(path.read_bytes()).digest())
            for path in root.rglob("*") if path.is_file() and not path.is_symlink()}


def package_guides():
    package = files("reqspindle").joinpath("guides")
    return {name: package.joinpath(name).read_bytes() for name in GUIDES}


def expected_manifest(data):
    return {"manifest_version": "0.1", "guides": {
        name: {"exported_version": version("reqspindle"),
               "sha256": sha256(raw).hexdigest()} for name, raw in data.items()
    }}


def compact(manifest):
    return (json.dumps(manifest, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def init(root, *args, expect=0):
    return run(root, "init", "--name", "Starter", "--namespace", "DEMO", *args, expect=expect)


@pytest.mark.parametrize("custom,committed", [(None, False), ("project records", True)])
def test_201_exact_output(tmp_path, custom, committed):
    root = tmp_path.resolve()
    git(root, "init", "-q")
    git(root, "config", "maintenance.auto", "false")
    git(root, "config", "gc.auto", "0")
    (root / "AGENTS.md").write_bytes(b"keep")
    if committed:
        commit(root)
    before = inventory(root)
    flags = [] if custom is None else ["--artifacts-dir", custom]
    init(root, *flags)
    layout = STARTER if custom is None else {
        f"{custom}/{path.rsplit('/', 1)[-1]}": name for path, name in STARTER.items()
    }
    expected = {f"{path}/{name}" for path, name in layout.items()}
    files_expected = expected | {"reqspindle.yaml"} | {
        f"docs/reqspindle/{name}" for name in (*GUIDES, "manifest.json")
    }
    assert set(inventory(root)) - set(before) == files_expected
    assert {key: inventory(root)[key] for key in before} == before
    for path in expected:
        assert yaml.safe_load((root / path).read_bytes()) == {"schema_version": "0.1", "artifacts": []}
    assert yaml.safe_load((root / "reqspindle.yaml").read_bytes()) == {
        "config_version": "0.1", "project": "Starter",
        "sources": [{"key": "project", "path": ".", "namespaces": ["DEMO"],
                     "include": [f"{path}/*.{extension}" for path in layout
                                 for extension in ("yaml", "md")]}],
    }
    data = package_guides()
    export = root / "docs" / "reqspindle"
    assert {name: (export / name).read_bytes() for name in GUIDES} == data
    assert (export / "manifest.json").read_bytes() == compact(expected_manifest(data))


@pytest.mark.parametrize("layout,exitcode", [
    ("../escape", 2), ("a/**", 2), ("/absolute", 2), ("", 2),
    (".GiT", 1), ("docs/reqspindle", 1), ("reqspindle.yaml", 1),
])
def test_201_layout_refusal(tmp_path, layout, exitcode):
    root = tmp_path.resolve()
    git(root, "init", "-q")
    before = inventory(root)
    init(root, "--artifacts-dir", layout, expect=exitcode)
    assert inventory(root) == before


def test_200_201_prerequisites_and_usage(tmp_path):
    root = tmp_path.resolve()
    git(root, "init", "-q")
    for args in (("init", "--name", "x"), ("init", "--namespace", "X"),
                 ("docs", "--force"), ("docs", "--check", "--update"),
                 ("docs", "--check", "--check"), ("next-id", "--namespace", "X"),
                 ("next-id", "--type", "actor", "--type", "actor")):
        error = run(root, *args, expect=2)
        assert not error.stdout and b"usage:" in error.stderr
    for args in (("--name", " ", "--namespace", "DEMO"),
                 ("--name", "Name", "--namespace", "demo")):
        assert b"namespace" in run(root, "init", *args, expect=2).stderr
    init(root)
    run(root, "validate", "--format", "json", expect=2)
    run(root, "build", "--format", "json", expect=2)
    assert b"DEMO-REQ-001" in run(root, "next-id", "--type", "requirement", no_git=True).stdout


def test_201_209_unborn_first_commit_and_installed_guide(tmp_path):
    root = tmp_path.resolve()
    git(root, "init", "-q", "-b", "team/start")
    metadata = inventory(root / ".git")
    init(root)
    assert inventory(root / ".git") == metadata
    for command in ("validate", "build"):
        result = run(root, command, "--format", "json", expect=2)
        assert b"GIT_HEAD_UNRESOLVED" in result.stdout
    commit(root)
    result = json.loads(run(root, "validate", "--format", "json").stdout)
    assert result["status"] == "success"
    assert result["summary"]["files"] == 9 and result["summary"]["artifacts"] == 0
    assert result["graph"] == {"artifacts": [], "incoming": {}}

    exported = root / "docs" / "reqspindle"
    guide = package_guides()["quick-start.md"]
    assert guide == (exported / "quick-start.md").read_bytes()
    # Windows checkouts can use CRLF. The exported bytes were checked above.
    normalized = guide.replace(b"\r\n", b"\n")
    start = normalized.split(b"## Start a project", 1)[1].split(b"## Add your first artifact", 1)[0]
    assert (b"ReqSpindle M4 supports Linux and macOS. Windows support for initialization,\n"
            b"validation and guide management applies to the historical v0.3.2 release.\n\n"
            b"```sh\nreqspindle build\n```") in start
    run(root, "docs", "--check", no_git=True)


@pytest.mark.parametrize("kind", ["loose", "symbolic", "packed", "packed_zero",
                                  "malformed_packed", "nonbranch", "detached"])
def test_201_unborn_rejects_broken_or_ambiguous_head(tmp_path, kind):
    root = tmp_path.resolve()
    git(root, "init", "-q", "-b", "starter")
    metadata = root / ".git"
    head = metadata / "HEAD"
    ref = "refs/heads/starter"
    if kind == "loose":
        (metadata / ref).write_bytes(b"invalid object name\n")
    elif kind == "symbolic":
        (metadata / ref).write_bytes(b"ref: refs/heads/another\n")
    elif kind in {"packed", "packed_zero", "malformed_packed"}:
        oid = {"packed": "1" * 40, "packed_zero": "0" * 40, "malformed_packed": "bad"}[kind]
        (metadata / "packed-refs").write_bytes(f"{oid} {ref}\n".encode())
    elif kind == "nonbranch":
        head.write_bytes(b"ref: refs/tags/starter\n")
    else:
        head.write_bytes(b"1" * 40 + b"\n")

    before = inventory(root)
    result = init(root, expect=2)
    assert result.stdout == b"" and result.stderr
    assert inventory(root) == before


@pytest.mark.parametrize("mode", ["init", "export", "check", "update", "force"])
def test_200_closed_stdout_retains_onboarding_outcomes(tmp_path, mode):
    root = tmp_path.resolve()
    guide_dir = root / "docs" / "reqspindle"
    data = package_guides()
    sentinel = root / "AGENTS.md"
    sentinel.write_bytes(b"preserve")
    options = ["docs"]
    if mode == "init":
        git(root, "init", "-q")
        options = ["init", "--name", "Starter", "--namespace", "DEMO"]
    elif mode != "export":
        run(root, "docs")
        if mode == "check":
            options += ["--check"]
        else:
            guide = guide_dir / "quick-start.md"
            options += ["--update"]
            if mode == "force":
                guide.write_bytes(b"local edit")
                options += ["--force"]
            else:
                guide.unlink()

    before = inventory(root)
    result = run(root, *options, expect=2, closed_stdout=True)
    assert result.stdout is None
    assert b"Could not deliver the operation summary to stdout." in result.stderr
    assert b"Traceback" not in result.stderr and b"BrokenPipeError" not in result.stderr
    after = inventory(root)
    assert after["AGENTS.md"] == before["AGENTS.md"]
    assert (guide_dir / "manifest.json").read_bytes() == compact(expected_manifest(data))
    assert {name: (guide_dir / name).read_bytes() for name in GUIDES} == data
    assert {path.name for path in guide_dir.iterdir()} == {*GUIDES, "manifest.json"}

    if mode == "check":
        assert after == before
        assert b"quick-start.md current" in result.stderr
    elif mode == "update":
        assert b"quick-start.md restored" in result.stderr
    elif mode == "force":
        assert b"quick-start.md replaced local edits" in result.stderr
    elif mode == "init":
        assert {k: v for k, v in after.items() if k.startswith(".git/")} == {
            k: v for k, v in before.items() if k.startswith(".git/")
        }
        assert "reqspindle.yaml" in after
        assert all(f"{parent}/{name}" in after for parent, name in STARTER.items())
        assert b"Created reqspindle.yaml" in result.stderr
    else:
        assert b"Created manifest.json" in result.stderr


def test_202_worktree_boundaries(tmp_path):
    root = tmp_path.resolve()
    bare = root / "bare"
    git(root, "init", "--bare", str(bare))
    before = inventory(bare)
    init(bare, expect=1)
    assert inventory(bare) == before
    normal = root / "ordinary"
    normal.mkdir()
    git(normal, "init", "-q")
    sub = normal / "subdirectory"
    sub.mkdir()
    assert run(sub, "init", "--name", "Starter", "--namespace", "DEMO", expect=1).stderr
    (normal / "keep").touch()
    commit(normal)
    linked = root / "linked"
    git(normal, "worktree", "add", "--detach", str(linked))
    init(linked, expect=2)
    nested = normal / "docs"
    nested.mkdir()
    (nested / ".gIt").write_bytes(b"invalid marker still blocks writes")
    before = inventory(normal)
    init(normal, expect=1)
    assert inventory(normal) == before
    windows_or_posix_link(root, normal, root / "redirect")
    run(root, "init", "--project", root / "redirect", "--name", "Starter", "--namespace", "DEMO", expect=2)
    run(root, "docs", "--output-dir", root / "redirect" / "guides", "--check", expect=2)


def windows_or_posix_link(root, target, link):
    if os.name == "nt":
        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(target)],
                       cwd=root, check=True, capture_output=True)
    else:
        link.symlink_to(target, target_is_directory=True)


@pytest.mark.parametrize("action", ["init", "export"])
@pytest.mark.parametrize("kind", ["regular", "symlink"])
def test_201_210_preflight_existing(tmp_path, action, kind):
    root = tmp_path.resolve()
    guides = root / "docs" / "reqspindle"
    guides.mkdir(parents=True)
    if action == "init":
        git(root, "init", "-q")
    path = guides / "manifest.json"
    target = root / "sentinel"
    target.write_bytes(b"keep")
    if kind == "symlink":
        path.symlink_to(target)
    else:
        path.write_bytes(b"existing")
    before = inventory(root)
    if action == "init":
        init(root, expect=1)
    else:
        run(root, "docs", no_git=True, expect=1)
    assert inventory(root) == before


def test_202_210_creation_faults(tmp_path, monkeypatch, capsys):
    root = tmp_path.resolve()
    original_open = managed_files.exclusive_file
    original_write = managed_files.write_bytes
    for operation, paths in (
        ("init", [
            "reqspindle.yaml",
            *(f"{parent}/{name}" for parent, name in STARTER.items()),
            *(f"docs/reqspindle/{name}" for name in (*GUIDES, "manifest.json")),
        ]),
        ("docs", [*GUIDES, "manifest.json"]),
    ):
        for index, failed_path in enumerate(paths):
            name = Path(failed_path).name
            for fault in ("collision", "write"):
                fixture = root / f"{operation}-{index}-{fault}"
                fixture.mkdir()
                if operation == "init":
                    git(fixture, "init", "-q")
                visited = []

                def exclusive(directory, actual):
                    visited.append(directory.path / actual)
                    if actual == name and fault == "collision":
                        with (directory.path / actual).open("xb") as competitor:
                            competitor.write(b"competing bytes")
                    return original_open(directory, actual)

                def write(descriptor, data, progress):
                    if visited[-1].name == name and fault == "write":
                        os.write(descriptor, data[:3])
                        progress(3)
                        raise OSError("injected partial write")
                    return original_write(descriptor, data, progress)

                with monkeypatch.context() as patch:
                    patch.setattr(managed_files, "exclusive_file", exclusive)
                    patch.setattr(managed_files, "write_bytes", write)
                    if operation == "init":
                        status = onboarding.initialize(fixture, "Starter", "DEMO", None)
                    else:
                        status = onboarding.docs(fixture / "guides", check=False,
                                                 update=False, force=False)
                assert status == 2
                output_root = fixture if operation == "init" else fixture / "guides"
                assert [path.relative_to(output_root).as_posix() for path in visited] == paths[:index + 1]
                output = capsys.readouterr()
                created = [
                    line.removeprefix("Created ") for line in output.out.splitlines()
                    if line.startswith("Created ") and not line.startswith("Created directory ")
                ]
                errors = output.err.splitlines()
                assert created == paths[:index]
                assert [line for line in errors if line.startswith("Failed output ")] == [
                    f"Failed output {failed_path}.",
                ]
                assert [line for line in errors if line.startswith("Remaining ")] == [
                    "Remaining " + ", ".join(paths[index:]),
                ]
                assert "move partial output aside" in output.err
                incomplete = [line for line in errors if line.startswith("Possibly incomplete ")]
                if fault == "collision":
                    assert incomplete == []
                    assert visited[-1].read_bytes() == b"competing bytes"
                else:
                    assert incomplete == [f"Possibly incomplete {failed_path} (3 bytes written)."]
                    assert len(visited[-1].read_bytes()) == 3



@pytest.fixture
def exported(tmp_path):
    root = tmp_path.resolve()
    parent = root / "external guides"
    run(root, "docs", "--output-dir", parent, no_git=True)
    return parent


def maintain(parent, *flags, expect=0):
    return run(parent.parent, "docs", "--output-dir", parent, *flags, no_git=True, expect=expect)


def mixed(parent):
    data = package_guides()
    manifest = expected_manifest(data)
    edited, stale, missing = (parent / name for name in GUIDES)
    edited.write_bytes(b"local edit")
    stale.write_bytes(b"old guide")
    manifest["guides"][stale.name] = {
        "exported_version": "0.2.0", "sha256": sha256(stale.read_bytes()).hexdigest(),
    }
    missing.unlink()
    (parent / "manifest.json").write_bytes(compact(manifest))
    return manifest


def test_210_211_mixed_check_update_force(exported):
    assert b"current" in maintain(exported, "--check").stdout
    before = mixed(exported)
    unrelated = exported / "AGENTS.md"
    unrelated.write_bytes(b"sentinel")
    files_before = inventory(exported)
    checked = maintain(exported, "--check", expect=1)
    assert all(state in checked.stdout for state in (b"modified", b"outdated", b"missing"))
    assert inventory(exported) == files_before
    update = maintain(exported, "--update", expect=1)
    assert b"preserved local edits" in update.stdout and b"restored" in update.stdout
    data = package_guides()
    expected = expected_manifest(data)
    expected["guides"][GUIDES[0]] = before["guides"][GUIDES[0]]
    assert (exported / "manifest.json").read_bytes() == compact(expected)
    assert (exported / GUIDES[0]).read_bytes() == b"local edit"
    assert all((exported / name).read_bytes() == data[name] for name in GUIDES[1:])
    force = maintain(exported, "--update", "--force")
    assert b"replaced local edits" in force.stdout
    assert (exported / "manifest.json").read_bytes() == compact(expected_manifest(data))
    assert set(inventory(exported)) == {*GUIDES, "manifest.json", "AGENTS.md"}
    assert inventory(exported)["AGENTS.md"] == files_before["AGENTS.md"]


@pytest.mark.parametrize("kind", ["malformed", "absent", "duplicate", "version", "extra", "unsafe"])
def test_210_invalid_manifest(exported, kind):
    manifest = exported / "manifest.json"
    raw = manifest.read_bytes()
    if kind in {"absent", "unsafe"}:
        manifest.unlink()
        if kind == "unsafe":
            external = exported.parent / "outside.json"
            external.write_bytes(raw)
            manifest.symlink_to(external)
    elif kind == "malformed":
        manifest.write_bytes(b"{")
    elif kind == "duplicate":
        manifest.write_bytes(raw.replace(b'"manifest_version":', b'"manifest_version":"0.1","manifest_version":'))
    elif kind == "version":
        manifest.write_bytes(raw.replace(b'"0.1"', b'"0.2"', 1))
    else:
        manifest.write_bytes(raw.replace(b'"guides":', b'"extra":1,"guides":'))
    before = inventory(exported.parent)
    for flags in (("--check",), ("--update",), ("--update", "--force")):
        result = maintain(exported, *flags, expect=2)
        if kind != "unsafe":
            assert b"move" in result.stderr.lower()
        assert inventory(exported.parent) == before


@pytest.mark.parametrize("force", [False, True])
@pytest.mark.parametrize("boundary", ["guide", "manifest"])
@pytest.mark.parametrize("changed", ["guide", "manifest"])
def test_211_concurrent_interference(exported, monkeypatch, force, boundary, changed):
    manifest = mixed(exported)
    guide_name = GUIDES[0] if force else GUIDES[1]
    guide = exported / guide_name
    manifest_path = exported / "manifest.json"
    original = managed_files.WriteTree.directory

    def before_publication(tree, relative, **options):
        staging = list(exported.glob(".reqspindle-*.tmp"))
        # During the guide operation it has old/local bytes. During the
        # manifest operation it already has the exact installed bytes.
        installed = guide.read_bytes() == package_guides()[guide_name]
        trigger = changed_path.exists() and changed_path.read_bytes() != b"external edit"
        if staging and installed == (boundary == "manifest") and trigger:
            changed_path.write_bytes(b"external edit")
        return original(tree, relative, **options)

    changed_path = guide if changed == "guide" else manifest_path
    monkeypatch.setattr(managed_files.WriteTree, "directory", before_publication)
    status = onboarding.docs(exported, check=False, update=True, force=force)
    assert status == 2
    assert changed_path.read_bytes() == b"external edit"
    if changed == "guide":
        assert manifest_path.read_bytes() == compact(manifest)
    assert not list(exported.glob(".reqspindle-*.tmp"))


def test_211_native_interruption_and_shared_inode(exported):
    manifest = mixed(exported)
    # First guide must qualify as stale in the normal update subprocess.
    guide = exported / GUIDES[0]
    entry = manifest["guides"][guide.name]
    entry.update(exported_version="0.2.0", sha256=sha256(guide.read_bytes()).hexdigest())
    manifest_path = exported / "manifest.json"
    old_manifest = compact(manifest)
    manifest_path.write_bytes(old_manifest)
    sibling = exported.parent / "shared inode"
    os.link(guide, sibling)
    original = sibling.read_bytes()
    original_inode = sibling.stat().st_ino
    script = """
import os
from pathlib import Path
import sys
from reqspindle.managed_files import WriteTree
from reqspindle.onboarding import docs
publish = WriteTree.managed_publish
def interrupted(self, *args, **kwargs):
    publish(self, *args, **kwargs)
    os._exit(73)
WriteTree.managed_publish = interrupted
raise SystemExit(docs(Path(sys.argv[1]), check=False, update=True, force=False))
"""
    child = subprocess.run([sys.executable, "-c", script, str(exported)], capture_output=True)
    assert child.returncode == 73, child.stderr
    assert manifest_path.read_bytes() == old_manifest
    assert guide.read_bytes() == package_guides()[guide.name]
    assert sibling.read_bytes() == original and sibling.stat().st_ino == original_inode
    ordinary = maintain(exported, "--update", expect=1)
    assert b"agent-guide.md preserved local edits" in ordinary.stdout
    assert json.loads(manifest_path.read_bytes())["guides"][guide.name] == entry
    force = maintain(exported, "--update", "--force")
    assert b"agent-guide.md replaced local edits" in force.stdout
    assert manifest_path.read_bytes() == compact(expected_manifest(package_guides()))
    assert sibling.read_bytes() == original and sibling.stat().st_ino == original_inode


def test_211_native_no_clobber(exported, monkeypatch):
    destination = exported / GUIDES[0]
    destination.unlink()
    before = (exported / "manifest.json").read_bytes()
    original = managed_files.publish

    def competitor(directory, staged, target, replace):
        (directory.path / target).write_bytes(b"intruder")
        return original(directory, staged, target, replace)

    monkeypatch.setattr(managed_files, "publish", competitor)
    assert onboarding.docs(exported, check=False, update=True, force=False) == 2
    assert destination.read_bytes() == b"intruder"
    assert (exported / "manifest.json").read_bytes() == before
    assert not list(exported.glob(".reqspindle-*.tmp"))


def test_202_native_ancestor_move(exported, monkeypatch):
    original = managed_files.WriteTree.directory
    guide = exported / GUIDES[0]
    guide.unlink()
    moved = exported.with_name("moved")

    def move_after_staging(tree, relative, **options):
        if not moved.exists() and list(exported.glob(".reqspindle-*.tmp")):
            if os.name == "nt":
                with pytest.raises(PermissionError):
                    exported.rename(moved)
            else:
                exported.rename(moved)
                exported.mkdir()
        return original(tree, relative, **options)

    monkeypatch.setattr(managed_files.WriteTree, "directory", move_after_staging)
    status = onboarding.docs(exported, check=False, update=True, force=False)
    if os.name == "nt":
        assert status == 0 and guide.is_file()
    else:
        assert status == 2
        assert list(exported.iterdir()) == []
        assert not (moved / guide.name).exists()
        assert not list(moved.glob(".reqspindle-*.tmp"))


@pytest.mark.skipif(os.name != "nt", reason="Windows handle-sharing semantics")
def test_211_windows_sharing_violation(exported):
    guide = exported / GUIDES[0]
    guide.write_bytes(b"local")
    with managed_files.fs.open_directory(exported) as directory:
        with directory.file(guide.name):
            maintain(exported, "--update", "--force", expect=2)
            assert guide.read_bytes() == b"local"
    maintain(exported, "--update", "--force")
