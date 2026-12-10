"""RSP-TST-059 POSIX primitives, with cross-process overlap observations."""

import subprocess
import sys

import pytest

from reqspindle.portal.destination import UnsafeDestination, lock_existing_parent, rename_exclusive

pytestmark = pytest.mark.skipif(sys.platform not in {"darwin", "linux"}, reason="POSIX adapter")


def test_exact_spelling_and_native_no_clobber(tmp_path):
    (tmp_path / "source").write_bytes(b"first")
    (tmp_path / "destination").write_bytes(b"second")
    with lock_existing_parent(tmp_path / "destination") as plan:
        with pytest.raises(FileExistsError):
            rename_exclusive(plan.anchor, "source", "destination")
        rename_exclusive(plan.anchor, "source", "free")
        assert (tmp_path / "free").read_bytes() == b"first"
        assert (tmp_path / "destination").read_bytes() == b"second"
    with pytest.raises(UnsafeDestination):
        with lock_existing_parent(tmp_path / "DESTINATION"):
            pytest.fail("case alias was granted")


def test_nonblocking_ancestor_lock_is_physical_and_cross_process(tmp_path):
    child = tmp_path / "child"
    child.mkdir()
    probe = (
        "import sys; from pathlib import Path; "
        "from reqspindle.portal.destination import lock_existing_parent\n"
        "try:\n    with lock_existing_parent(Path(sys.argv[1])): sys.exit(0)\n"
        "except BlockingIOError:\n    sys.exit(5)\n"
    )
    command = [sys.executable, "-c", probe, str(child / "portal")]
    with lock_existing_parent(tmp_path / "portal"):
        assert subprocess.run(command, timeout=5).returncode == 5
    assert subprocess.run(command, timeout=5).returncode == 0


def test_rechecks_held_ancestry_and_rejects_symlink(tmp_path):
    parent = tmp_path / "original"
    parent.mkdir()
    target = tmp_path / "elsewhere"
    with lock_existing_parent(parent / "portal") as plan:
        parent.rename(target)
        parent.symlink_to(target, target_is_directory=True)
        with pytest.raises(UnsafeDestination):
            plan.recheck()


def test_discovers_earlier_anchor_after_destination_parents_appear(tmp_path):
    from reqspindle.portal.destination import journal_leaf, lock_journal_anchor

    path = tmp_path / "inner" / "portal"
    anchor_leaf = journal_leaf(("inner", "portal"))
    journal = tmp_path / anchor_leaf
    journal.write_bytes(b"intent")
    journal.chmod(0o600)
    path.parent.mkdir()
    with lock_journal_anchor(path) as (plan, name):
        assert name == anchor_leaf
        assert plan.anchor.path == tmp_path
        assert plan.ancestors[-1].path == path.parent
        with pytest.raises(BlockingIOError):
            with lock_existing_parent(path):
                pytest.fail("the old anchor was not held exclusively")


def test_two_candidate_anchors_preserve_both(tmp_path):
    from reqspindle.portal.destination import journal_leaf, lock_journal_anchor

    child = tmp_path / "inner"
    child.mkdir()
    journals = (tmp_path / journal_leaf(("inner", "portal")), child / journal_leaf(("portal",)))
    for journal in journals:
        journal.write_bytes(b"possible intent")
        journal.chmod(0o600)
    with pytest.raises(UnsafeDestination, match="Multiple candidate journals"):
        with lock_journal_anchor(child / "portal"):
            pytest.fail("ambiguous state acquired an anchor")
    assert all(journal.read_bytes() == b"possible intent" for journal in journals)
