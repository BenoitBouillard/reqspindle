"""Allocate one journal-owned parent or stage without adopting foreign entries."""

import os
import stat

from .destination import UnsafeDestination, _check_name, _exact_lookup, rename_exclusive
from .journal import advance_journal, journal_leaf, read_bound_journal
from .native_identity import identity_for_handle


def _directory_identity(directory):
    return identity_for_handle(directory.descriptor).wire()


def _empty_identity(parent, name):
    """Prove that a reserved entry is a private, empty directory on this volume."""
    before = parent.stat(name)
    with parent.directory(name) as directory:
        opened = os.fstat(directory.descriptor)
        if (not os.path.samestat(before, opened) or not stat.S_ISDIR(opened.st_mode)
                or opened.st_uid != os.geteuid() or opened.st_mode & 0o077
                or opened.st_dev != os.fstat(parent.descriptor).st_dev or directory.names()):
            raise UnsafeDestination("Allocation entry is not a private empty reservation")
        return _directory_identity(directory)


def reserve_next_directory(plan, root, expected):
    """Advance the next reservation and return its durable journal record.

    Callers reopen the protected chain before reserving another missing parent.
    """
    name = journal_leaf(expected["destination_suffix"])
    current = read_bound_journal(plan, root, name)
    if current != expected or current["phase"] != "staging" or current["stage_identity"] is not None:
        raise UnsafeDestination("Journal has no eligible reservation to perform")
    suffix = current["destination_suffix"]
    anchor_index = plan.ancestors.index(plan.anchor)
    created = current["created_parents"]
    if len(created) >= len(suffix) or anchor_index + len(created) >= len(plan.ancestors):
        raise UnsafeDestination("Recorded allocation ancestry is missing")
    for index, item in enumerate(created):
        parent, child = plan.ancestors[anchor_index + index:anchor_index + index + 2]
        if (item["leaf"] != suffix[index] or child.path.name != item["leaf"]
                or _directory_identity(parent) != item["parent"]
                or _directory_identity(child) != item["identity"]):
            raise UnsafeDestination("Previously allocated parent identity changed")
    parent = plan.ancestors[anchor_index + len(created)]
    parent_id = _directory_identity(parent)
    purpose = "parent" if len(created) < len(suffix) - 1 else "stage"
    final_leaf = suffix[len(created)] if purpose == "parent" else current["stage_leaf"]
    allocations = current["allocations"]
    pending = allocations[-1] if allocations and allocations[-1]["state"] != "published" else None
    ordinal = len(allocations) - 1 if pending else len(allocations)
    temp_leaf = f'.reqspindle-reserve-{current["nonce"]}-{ordinal}'
    _check_name(final_leaf)
    _check_name(temp_leaf)
    if final_leaf == temp_leaf:
        raise UnsafeDestination("Reservation aliases the destination")
    binding = {"parent": parent_id, "temp_leaf": temp_leaf, "final_leaf": final_leaf, "purpose": purpose}

    def update(allocation, *, new=False, **fields):
        nonlocal current
        earlier = current["allocations"] if new else current["allocations"][:-1]
        updated = {**current, **fields, "allocations": [*earlier, allocation]}
        advance_journal(plan, root, current, updated)
        current = updated

    if pending is None:
        if _exact_lookup(parent, final_leaf) or _exact_lookup(parent, temp_leaf):
            raise UnsafeDestination("Unowned path occupies a reservation")
        pending = {**binding, "state": "intent", "identity": None}
        update(pending, new=True)
    elif any(pending[key] != value for key, value in binding.items()):
        raise UnsafeDestination("Pending reservation differs from the journal binding")

    plan.recheck()
    if pending["state"] == "intent":
        if _exact_lookup(parent, final_leaf):
            raise UnsafeDestination("Unbound reservation already has a final entry")
        if not _exact_lookup(parent, temp_leaf):
            os.mkdir(temp_leaf, 0o700, dir_fd=parent.descriptor)
        identity = _empty_identity(parent, temp_leaf)
        os.fsync(parent.descriptor)
        pending = {**pending, "state": "bound", "identity": identity}
        update(pending)

    plan.recheck()
    if _directory_identity(parent) != parent_id:
        raise UnsafeDestination("Reservation parent changed")
    if _exact_lookup(parent, temp_leaf):
        if _empty_identity(parent, temp_leaf) != pending["identity"]:
            raise UnsafeDestination("Reserved temporary directory identity changed")
        rename_exclusive(parent, temp_leaf, final_leaf)
    if _empty_identity(parent, final_leaf) != pending["identity"]:
        raise UnsafeDestination("Published reservation identity changed")
    os.fsync(parent.descriptor)
    published = {**pending, "state": "published"}
    if purpose == "stage":
        update(published, stage_identity=pending["identity"], parent=parent_id)
    else:
        inventory = [*created, {"leaf": final_leaf, "parent": parent_id, "identity": pending["identity"]}]
        update(published, created_parents=inventory)
    return current
