"""Commit local association state and finish an installed POSIX transaction."""

from hashlib import sha256
import os

from ..report import render_json
from .activation import _namespaced_record, _verify_prior, _verify_tree
from .canonical import json_value, read_json
from .cleanup import remove_verified_subset
from .destination import UnsafeDestination, _exact_lookup, check_bound_name, journal_leaf, rename_exclusive
from .identity import manifest_for_proof
from .inventory import MANIFEST
from .journal import _read_bound_journal, advance_journal, flush_private_record
from .ownership import make_local_association, read_protected_association


def _commit_association(plan, parent, record):
    leaf = record["association_leaf"]
    old, new = record["old_association"], record["new_association"]
    prior = render_json(old) if old is not None else None
    intended = render_json(new) if new is not None else None
    observed, info = read_protected_association(parent, leaf, old, new)
    if observed == intended:
        return
    if observed != prior:
        raise UnsafeDestination("Association changed before commit")
    if new is not None:
        temporary = flush_private_record(parent, new)
    plan.recheck()
    if info is not None:
        check_bound_name(parent, leaf, info)
    if new is None:
        os.unlink(leaf, dir_fd=parent.descriptor)
    elif info is None:
        rename_exclusive(parent, temporary, leaf)
    else:
        os.replace(temporary, leaf, src_dir_fd=parent.descriptor, dst_dir_fd=parent.descriptor)
    os.fsync(parent.descriptor)
    if read_protected_association(parent, leaf, old, new)[0] != intended:
        raise UnsafeDestination("Committed association does not match the journal")


def _cleanup_inventory(record, prior):
    previous = record["previous"]
    if previous["state"] != "managed":
        if prior is not None:
            raise UnsafeDestination("Unexpected witness for absent or empty prior destination")
        return []
    if prior is None:
        raise UnsafeDestination("Prior managed tree has no cleanup witness")
    raw = render_json(manifest_for_proof(json_value(read_json(prior.proof)), prior.entries))
    if sha256(raw).hexdigest() != previous["manifest_digest"]:
        raise UnsafeDestination("Cleanup witness differs from the prior manifest")
    return sorted(
        [*(entry.wire() for entry in prior.entries),
         {"path": MANIFEST, "size": len(raw), "sha256": previous["manifest_digest"]}],
        key=lambda entry: entry["path"],
    )


def finish_verified_install(plan, root, expected, stage, prior=None):
    """Finish an already installed tree or resume its interrupted cleanup."""
    record = _namespaced_record(plan, root, expected)
    if record["phase"] not in {"new_installed", "association_committed", "cleanup"}:
        raise UnsafeDestination("No verified installation to finish")
    parent = plan.ancestors[-1]
    active_leaf, backup_leaf = record["active_leaf"], record["backup_leaf"]
    if _exact_lookup(parent, record["stage_leaf"]):
        raise UnsafeDestination("Reserved stage name is occupied after installation")

    def verify_active():
        plan.recheck()
        _verify_tree(parent, active_leaf, record["stage_identity"], record["new_manifest_digest"], stage)

    verify_active()
    provenance = json_value(read_json(stage.proof))["input"]["facts"]["provenance"]
    sources = provenance["sources"] or ()
    new_association = make_local_association(
        project_id=provenance["project_id"], project=provenance["project"],
        source=sources[0]["key"] if sources else None, root=record["root"], parent=record["parent"],
        active=record["stage_identity"], leaf=active_leaf, manifest_digest=record["new_manifest_digest"],
    )
    if new_association != record["new_association"]:
        raise UnsafeDestination("Association intent differs from the installed generation")
    if record["phase"] == "new_installed":
        _verify_prior(parent, backup_leaf, record, prior)
        _commit_association(plan, parent, record)
        committed = {**record, "phase": "association_committed"}
        advance_journal(plan, root, record, committed)
        record = committed
    intended = render_json(new_association) if new_association is not None else None
    if read_protected_association(parent, record["association_leaf"], record["old_association"], new_association)[0] != intended:
        raise UnsafeDestination("Installed generation association is unverified")

    inventory = _cleanup_inventory(record, prior)
    if record["phase"] == "association_committed":
        _verify_prior(parent, backup_leaf, record, prior)
        cleaning = {**record, "phase": "cleanup", "cleanup_inventory": inventory}
        advance_journal(plan, root, record, cleaning)
        record = cleaning
    if record["cleanup_inventory"] != inventory:
        raise UnsafeDestination("Recorded cleanup inventory differs from the verified backup")
    if record["previous"]["state"] != "absent":
        verify_active()
        remove_verified_subset(parent, backup_leaf, record["previous"]["identity"], inventory,
                               plan.recheck, allow_missing=True)
    elif _exact_lookup(parent, backup_leaf):
        raise UnsafeDestination("Unexpected backup appeared during cleanup")

    verify_active()
    if read_protected_association(parent, record["association_leaf"], record["old_association"], new_association)[0] != intended:
        raise UnsafeDestination("Installed generation association changed during cleanup")
    name = journal_leaf(record["destination_suffix"])
    current, info = _read_bound_journal(plan, root, name)
    if current != record:
        raise UnsafeDestination("Journal changed before final cleanup")
    plan.recheck()
    check_bound_name(plan.anchor, name, info)
    os.unlink(name, dir_fd=plan.anchor.descriptor)
    os.fsync(plan.anchor.descriptor)
