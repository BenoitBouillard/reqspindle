"""Verified POSIX namespace transitions beneath the held journal lock."""

from dataclasses import dataclass
import os

from ..filesystem import unsafe_stat
from .destination import UnsafeDestination, _exact_lookup, journal_leaf, rename_exclusive
from .inventory import InventoryEntry
from .journal import advance_journal, read_bound_journal
from .native_identity import identity_for_handle
from .stage_verification import verify_staged_inventory


@dataclass(frozen=True)
class TreeWitness:
    proof: bytes
    entries: tuple[InventoryEntry, ...]


def _namespaced_record(plan, root, expected):
    record = read_bound_journal(plan, root, journal_leaf(expected["destination_suffix"]))
    if record != expected or record["parent"] is None or len(plan.remaining) != 1:
        raise UnsafeDestination("Namespace transition requires the exact prepared checkpoint")
    return record


def _check_named(parent, leaf, observed):
    if not _exact_lookup(parent, leaf):
        raise UnsafeDestination("Verified tree disappeared")
    current = parent.stat(leaf)
    if (unsafe_stat(current) or not os.path.samestat(current, observed)
            or current.st_ctime_ns != observed.st_ctime_ns or current.st_mtime_ns != observed.st_mtime_ns):
        raise UnsafeDestination("Verified tree changed before its namespace transition")


def _verify_tree(parent, leaf, expected_identity, manifest_digest, witness):
    if not _exact_lookup(parent, leaf):
        raise UnsafeDestination("Expected managed tree is missing")
    with parent.directory(leaf) as directory:
        before = os.fstat(directory.descriptor)
        if identity_for_handle(directory.descriptor).wire() != expected_identity:
            raise UnsafeDestination("Managed tree physical identity differs from the journal")
        if manifest_digest is None:
            if witness is not None or directory.names():
                raise UnsafeDestination("Expected prior empty directory is occupied")
        elif witness is None or verify_staged_inventory(
            directory, witness.proof, witness.entries
        ).manifest_digest != manifest_digest:
            raise UnsafeDestination("Managed tree bytes differ from the journal")
    _check_named(parent, leaf, before)
    return before


def _verify_prior(parent, leaf, record, witness):
    prior = record["previous"]
    if prior["state"] == "absent":
        if witness is not None or _exact_lookup(parent, leaf):
            raise UnsafeDestination("Expected absent destination is occupied")
        return None
    return _verify_tree(parent, leaf, prior["identity"], prior.get("manifest_digest"), witness)


def _move(plan, parent, source, target, observed):
    plan.recheck()
    _check_named(parent, source, observed)
    rename_exclusive(parent, source, target)
    os.fsync(parent.descriptor)


def install_verified_stage(plan, root, expected, stage, prior=None):
    """Move the prior output aside, then install and verify the new tree.

    Stop at new_installed. Association commit and obsolete-tree cleanup are
    required separately before a caller can report successful activation.
    """
    record = _namespaced_record(plan, root, expected)
    if record["phase"] != "prepared":
        raise UnsafeDestination("Installation requires a prepared journal")
    parent = plan.ancestors[-1]
    active_leaf, stage_leaf, backup_leaf = (record[key] for key in ("active_leaf", "stage_leaf", "backup_leaf"))
    if _exact_lookup(parent, backup_leaf):
        raise UnsafeDestination("Reserved backup is already occupied")
    new = _verify_tree(parent, stage_leaf, record["stage_identity"], record["new_manifest_digest"], stage)
    previous = _verify_prior(parent, active_leaf, record, prior)
    if previous is not None:
        _move(plan, parent, active_leaf, backup_leaf, previous)
        _verify_prior(parent, backup_leaf, record, prior)
    saved = {**record, "phase": "old_saved"}
    advance_journal(plan, root, record, saved)

    _move(plan, parent, stage_leaf, active_leaf, new)
    _verify_tree(parent, active_leaf, record["stage_identity"], record["new_manifest_digest"], stage)
    installed = {**saved, "phase": "new_installed"}
    advance_journal(plan, root, saved, installed)
    return installed


def restore_interrupted_move(plan, root, expected, stage, prior=None):
    """Restore a verified backup after the old move landed and the stage remains staged."""
    record = _namespaced_record(plan, root, expected)
    if record["phase"] not in {"prepared", "old_saved", "restoring"} or record["previous"]["state"] == "absent":
        raise UnsafeDestination("Journal has no eligible interrupted move")
    parent = plan.ancestors[-1]
    active_leaf, stage_leaf, backup_leaf = (record[key] for key in ("active_leaf", "stage_leaf", "backup_leaf"))
    if _exact_lookup(parent, active_leaf):
        raise UnsafeDestination("Cannot restore into an occupied active name")
    _verify_tree(parent, stage_leaf, record["stage_identity"], record["new_manifest_digest"], stage)
    backup = _verify_prior(parent, backup_leaf, record, prior)
    if record["phase"] != "restoring":
        restoring = {**record, "phase": "restoring"}
        advance_journal(plan, root, record, restoring)
        record = restoring
    _move(plan, parent, backup_leaf, active_leaf, backup)
    _verify_prior(parent, active_leaf, record, prior)
    return record
