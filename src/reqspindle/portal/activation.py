"""Verified POSIX namespace transitions beneath the held journal lock."""

from dataclasses import dataclass
import os

from ..report import render_json
from .canonical import json_value, read_json
from .destination import UnsafeDestination, _exact_lookup, check_bound_name, journal_leaf, rename_exclusive
from .identity import manifest_for_proof
from .inventory import InventoryEntry
from .journal import advance_journal, read_bound_journal
from .native_identity import identity_for_handle
from .ownership import check_replacement_owner, read_protected_association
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
    check_bound_name(parent, leaf, before)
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
    check_bound_name(parent, source, observed)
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
    old_association = record["old_association"]
    observed, _ = read_protected_association(parent, record["association_leaf"], old_association, None)
    if observed != (render_json(old_association) if old_association is not None else None):
        raise UnsafeDestination("Prior active association changed before installation")
    provenance = json_value(read_json(stage.proof))["input"]["facts"]["provenance"]
    sources = provenance["sources"] or ()
    previous_record = record["previous"]
    check_replacement_owner(
        prior_manifest=manifest_for_proof(json_value(read_json(prior.proof)), prior.entries) if prior else None,
        prior_association=old_association, project_id=provenance["project_id"], project=provenance["project"],
        source=sources[0]["key"] if sources else None, root=record["root"], parent=record["parent"],
        active=previous_record.get("identity"), leaf=active_leaf,
        manifest_digest=previous_record.get("manifest_digest"),
    )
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
