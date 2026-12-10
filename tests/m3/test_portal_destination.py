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


def test_stage_writes_below_reserved_handle_and_preserves_foreign_files(tmp_path):
    import os

    from reqspindle.filesystem import open_directory
    from reqspindle.portal.stage_writer import PosixStageWriter

    stage_path = tmp_path / "stage"
    stage_path.mkdir(mode=0o700)
    with open_directory(stage_path) as directory:
        writer = PosixStageWriter(directory)
        writer.write("a/b/index.html", b"page")
        with pytest.raises(OSError):
            writer.write("a/b/index.html/child", b"must not replace file")
        (stage_path / "foreign").mkdir()
        with pytest.raises(FileExistsError):
            writer.write("foreign/index.html", b"must not adopt directory")
        writer.seal(b"{}\n")
        with pytest.raises(UnsafeDestination):
            writer.write("late.html", b"must retain sealed stage")
    assert (stage_path / "a/b/index.html").read_bytes() == b"page"
    assert (stage_path / "manifest.json").read_bytes() == b"{}\n"
    assert not list((stage_path / "foreign").iterdir())
    assert os.stat(stage_path / "a/b/index.html").st_mode & 0o077 == 0


def test_pinned_native_identity_survives_no_clobber_rename(tmp_path):
    from reqspindle.filesystem import open_directory
    from reqspindle.portal.native_identity import identity_for_handle

    child = tmp_path / "before"
    child.mkdir()
    with open_directory(tmp_path) as directory:
        with directory.directory("before") as opened:
            identity = identity_for_handle(opened.descriptor)
        rename_exclusive(directory, "before", "after")
        with directory.directory("after") as opened:
            assert identity_for_handle(opened.descriptor) == identity
        child.mkdir()
        with directory.directory("before") as opened:
            assert identity_for_handle(opened.descriptor) != identity
    assert identity.wire()["inode"].isdigit()


def test_published_intent_reopens_with_exact_physical_binding(tmp_path):
    from reqspindle.filesystem import open_directory
    from reqspindle.portal.destination import lock_journal_anchor
    from reqspindle.portal.journal import control_leaves, publish_initial_intent, read_bound_journal
    from reqspindle.portal.native_identity import identity_for_handle

    project = tmp_path / "source"
    project.mkdir()
    target = tmp_path / "missing" / "portal"
    nonce = "12345678-0000-4000-8000-000000000311"
    with open_directory(project) as root:
        with lock_journal_anchor(target) as (plan, found):
            assert found is None
            record = {
                "journal_version": 1, "nonce": nonce, "phase": "staging",
                "root": identity_for_handle(root.descriptor).wire(),
                "anchor": identity_for_handle(plan.anchor.descriptor).wire(),
                "parent": None, "destination_suffix": ["missing", "portal"], "active_leaf": "portal",
                **control_leaves("portal", nonce), "previous": {"state": "absent"},
                "stage_identity": None, "new_manifest_digest": None,
                "old_association": None, "new_association": None, "owned_stage_entries": [],
                "cleanup_inventory": [], "created_parents": [], "allocations": [],
            }
            name = publish_initial_intent(plan, root, record)
            with pytest.raises(FileExistsError):
                publish_initial_intent(plan, root, record)
        target.parent.mkdir()
        with lock_journal_anchor(target) as (plan, found):
            assert found == name
            assert read_bound_journal(plan, root, found) == record
        with open_directory(target.parent) as foreign_root:
            with lock_journal_anchor(target) as (plan, found):
                with pytest.raises(UnsafeDestination, match="project root identity"):
                    read_bound_journal(plan, foreign_root, found)
    assert not target.exists()


def test_journal_advances_atomically_and_preserves_prior_record_on_failed_replace(tmp_path, monkeypatch):
    from reqspindle.filesystem import open_directory
    from reqspindle.portal import journal
    from reqspindle.portal.destination import lock_journal_anchor
    from reqspindle.portal.native_identity import identity_for_handle

    project = tmp_path / "source"
    project.mkdir()
    target = tmp_path / "portal"
    nonce = "12345678-0000-4000-8000-000000000311"
    with open_directory(project) as root, lock_journal_anchor(target) as (plan, _):
        anchor = identity_for_handle(plan.anchor.descriptor).wire()
        original = {
            "journal_version": 1, "nonce": nonce, "phase": "staging",
            "root": identity_for_handle(root.descriptor).wire(),
            "anchor": anchor, "parent": anchor, "destination_suffix": ["portal"],
            "active_leaf": "portal", **journal.control_leaves("portal", nonce),
            "previous": {"state": "absent"}, "stage_identity": None, "new_manifest_digest": None,
            "old_association": None, "new_association": None, "owned_stage_entries": [],
            "cleanup_inventory": [], "created_parents": [], "allocations": [],
        }
        name = journal.publish_initial_intent(plan, root, original)
        stage = tmp_path / original["stage_leaf"]
        stage.mkdir(mode=0o700)
        with open_directory(stage) as stage_dir:
            identity = identity_for_handle(stage_dir.descriptor).wire()
        prepared = {**original, "phase": "prepared", "stage_identity": identity,
                    "new_manifest_digest": "a" * 64}
        with pytest.raises(UnsafeDestination, match="skips a phase"):
            journal.advance_journal(plan, root, original, {**prepared, "phase": "new_installed"})

        def fail(*args, **kwargs):
            raise OSError("injected replacement failure")

        with monkeypatch.context() as patch:
            patch.setattr(journal.os, "replace", fail)
            with pytest.raises(OSError, match="injected replacement failure"):
                journal.advance_journal(plan, root, original, prepared)
        assert journal.read_bound_journal(plan, root, name) == original
        journal.advance_journal(plan, root, original, prepared)
        assert journal.read_bound_journal(plan, root, name) == prepared
        with pytest.raises(UnsafeDestination, match="expected checkpoint"):
            journal.advance_journal(plan, root, original, prepared)
        assert journal.read_bound_journal(plan, root, name) == prepared


@pytest.mark.parametrize("crash_after_rename", [False, True])
def test_parent_and_stage_reservations_follow_bound_journal(tmp_path, monkeypatch, crash_after_rename):
    from reqspindle.filesystem import open_directory
    from reqspindle.portal import reservations
    from reqspindle.portal.destination import lock_journal_anchor
    from reqspindle.portal.journal import control_leaves, publish_initial_intent, read_bound_journal
    from reqspindle.portal.native_identity import identity_for_handle

    project = tmp_path / "source"
    project.mkdir()
    target = tmp_path / "missing" / "portal"
    nonce = "12345678-0000-4000-8000-000000000311"
    with open_directory(project) as root:
        with lock_journal_anchor(target) as (plan, _):
            record = {
                "journal_version": 1, "nonce": nonce, "phase": "staging",
                "root": identity_for_handle(root.descriptor).wire(),
                "anchor": identity_for_handle(plan.anchor.descriptor).wire(),
                "parent": None, "destination_suffix": ["missing", "portal"], "active_leaf": "portal",
                **control_leaves("portal", nonce), "previous": {"state": "absent"},
                "stage_identity": None, "new_manifest_digest": None,
                "old_association": None, "new_association": None, "owned_stage_entries": [],
                "cleanup_inventory": [], "created_parents": [], "allocations": [],
            }
            name = publish_initial_intent(plan, root, record)
            if crash_after_rename:
                real_rename = reservations.rename_exclusive

                def interrupted(*args):
                    real_rename(*args)
                    raise OSError("injected post-rename interruption")

                with monkeypatch.context() as patch:
                    patch.setattr(reservations, "rename_exclusive", interrupted)
                    with pytest.raises(OSError, match="post-rename"):
                        reservations.reserve_next_directory(plan, root, record)
                record = read_bound_journal(plan, root, name)
                assert record["allocations"][-1]["state"] == "bound"
            else:
                record = reservations.reserve_next_directory(plan, root, record)
        with lock_journal_anchor(target) as (plan, found):
            assert found == name
            if crash_after_rename:
                record = reservations.reserve_next_directory(plan, root, record)
            assert record["created_parents"][0]["leaf"] == "missing"
            record = reservations.reserve_next_directory(plan, root, record)
            assert record["allocations"][-1]["state"] == "published"
            with plan.ancestors[-1].directory(record["stage_leaf"]) as reserved:
                assert identity_for_handle(reserved.descriptor).wire() == record["stage_identity"]
                assert not reserved.names()
    assert not target.exists()
