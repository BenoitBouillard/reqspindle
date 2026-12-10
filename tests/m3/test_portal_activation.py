"""RSP-TST-059 POSIX installed and interrupted namespace transitions."""

import json
from pathlib import Path
import sys

import pytest

from reqspindle.filesystem import open_directory
from reqspindle.portal import activation
from reqspindle.portal.destination import UnsafeDestination, lock_journal_anchor
from reqspindle.portal.identity import manifest_for_proof
from reqspindle.portal.input import freeze_input
from reqspindle.portal.inventory import StageSink
from reqspindle.portal.journal import advance_journal, control_leaves, publish_initial_intent, read_bound_journal
from reqspindle.portal.native_identity import identity_for_handle
from reqspindle.portal.reservations import reserve_next_directory
from reqspindle.portal.stage_verification import verify_staged_inventory
from reqspindle.portal.stage_writer import PosixStageWriter
from reqspindle.portal.static import render_status_pages
from reqspindle.report import render_json

pytestmark = pytest.mark.skipif(sys.platform not in {"darwin", "linux"}, reason="POSIX namespace transitions")
FIXTURE = (Path(__file__).resolve().parents[2] /
           "docs/planning/m3-implementation/fixtures/normalized-input-1.valid.json")


def prepared(plan, root):
    identity = identity_for_handle(plan.anchor.descriptor).wire()
    nonce = "12345678-0000-4000-8000-000000000311"
    with plan.anchor.directory("portal") as prior:
        previous = {"state": "empty", "identity": identity_for_handle(prior.descriptor).wire()}
    record = {
        "journal_version": 1, "nonce": nonce, "phase": "staging", "anchor": identity, "parent": identity,
        "root": identity_for_handle(root.descriptor).wire(), "destination_suffix": ["portal"],
        "active_leaf": "portal", **control_leaves("portal", nonce), "previous": previous,
        "stage_identity": None, "new_manifest_digest": None, "old_association": None,
        "new_association": None, "owned_stage_entries": [], "cleanup_inventory": [],
        "created_parents": [], "allocations": [],
    }
    name = publish_initial_intent(plan, root, record)
    with_stage = reserve_next_directory(plan, root, record)
    with plan.anchor.directory(record["stage_leaf"]) as stage:
        writer = PosixStageWriter(stage)
        sink = StageSink(writer.write)
        render_status_pages(freeze_input(json.loads(FIXTURE.read_bytes())), sink, generator_version="0.3.0")
        with stage.file("generation.json") as (opened, _):
            proof = opened.read()
        witness = activation.TreeWitness(proof, sink.entries())
        writer.seal(render_json(manifest_for_proof(json.loads(proof), witness.entries)))
        verified = verify_staged_inventory(stage, proof, witness.entries)
    next_record = {**with_stage, "phase": "prepared", "new_manifest_digest": verified.manifest_digest}
    advance_journal(plan, root, with_stage, next_record)
    return name, next_record, witness


@pytest.mark.parametrize("interrupt", [False, True])
def test_install_and_recover_use_verified_no_clobber_moves(tmp_path, monkeypatch, interrupt):
    source = tmp_path / "source"
    source.mkdir()
    target = tmp_path / "portal"
    target.mkdir()
    with open_directory(source) as root:
        with lock_journal_anchor(target) as (plan, _):
            name, record, witness = prepared(plan, root)
            if interrupt:
                move = activation.rename_exclusive

                def interrupted(*args):
                    move(*args)
                    raise OSError("old tree moved before journal write")

                with monkeypatch.context() as patch:
                    patch.setattr(activation, "rename_exclusive", interrupted)
                    with pytest.raises(OSError, match="before journal write"):
                        activation.install_verified_stage(plan, root, record, witness)
                assert read_bound_journal(plan, root, name) == record
                assert not target.exists()
            else:
                installed = activation.install_verified_stage(plan, root, record, witness)
                assert installed["phase"] == "new_installed"
                assert (target / "portal.json").is_file()
                assert not list((tmp_path / record["backup_leaf"]).iterdir())
                return

        with lock_journal_anchor(target) as (plan, found):
            assert name == found
            target.mkdir()
            (target / "foreign").write_bytes(b"untouched")
            with pytest.raises(UnsafeDestination, match="occupied"):
                activation.restore_interrupted_move(plan, root, record, witness)
            assert (target / "foreign").read_bytes() == b"untouched"
            (target / "foreign").unlink()
            target.rmdir()
            restored = activation.restore_interrupted_move(plan, root, record, witness)
            assert restored["phase"] == "restoring"
            assert not list(target.iterdir())
            assert (tmp_path / record["stage_leaf"] / "portal.json").is_file()


def test_installed_tree_survives_cleanup_failure_and_journal_is_cleared_on_retry(tmp_path, monkeypatch):
    from reqspindle.portal import completion

    source = tmp_path / "source"
    source.mkdir()
    target = tmp_path / "portal"
    target.mkdir()
    with open_directory(source) as root:
        with lock_journal_anchor(target) as (plan, _):
            name, record, witness = prepared(plan, root)
            installed = activation.install_verified_stage(plan, root, record, witness)
            active_bytes = (target / "portal.json").read_bytes()
            backup = tmp_path / record["backup_leaf"]

            def interrupted(*args, **kwargs):
                raise OSError("injected cleanup failure")

            with monkeypatch.context() as patch:
                patch.setattr(completion, "remove_verified_subset", interrupted)
                with pytest.raises(OSError, match="cleanup failure"):
                    completion.finish_verified_install(plan, root, installed, witness)
            if record["previous"]["identity"]["birth_ns"] is None:
                pytest.skip("This filesystem cannot establish exact prior directory continuity")
            assert backup.is_dir()
            assert (target / "portal.json").read_bytes() == active_bytes
        with lock_journal_anchor(target) as (plan, found):
            assert name == found
            cleaning = read_bound_journal(plan, root, name)
            assert cleaning["phase"] == "cleanup"
            completion.finish_verified_install(plan, root, cleaning, witness)
        assert not backup.exists()
        assert not (tmp_path / name).exists()
        assert (target / "portal.json").read_bytes() == active_bytes
