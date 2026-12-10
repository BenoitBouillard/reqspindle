"""Canonical managed intent publication and physical-anchor binding."""

import os
import secrets
import stat
import sys
from hashlib import sha256

from ..report import render_json
from ..schema import portal_schema, validator
from .canonical import json_value, read_json
from .destination import UnsafeDestination, _exact_lookup, journal_leaf, rename_exclusive
from .inventory import MAX_TREE_BYTES
from .native_identity import identity_for_handle

_SCHEMA = portal_schema("managed-transaction-1")
JOURNAL = validator({"$ref": _SCHEMA["$id"] + "#/$defs/journal"})

_NEXT_PHASES = {
    "staging": {"staging", "prepared"},
    "prepared": {"old_saved", "restoring"},
    "old_saved": {"new_installed", "restoring"},
    "new_installed": {"association_committed", "restoring"},
    "association_committed": {"cleanup"},
    "cleanup": set(),
    "restoring": set(),
}
_FIXED = ("journal_version", "nonce", "root", "anchor", "destination_suffix",
          "active_leaf", "stage_leaf", "backup_leaf", "association_leaf", "previous",
          "old_association")
_ALLOCATION_STATES = ("intent", "bound", "published")


def control_leaves(active, nonce):
    prefix = sha256(active.encode("utf-8")).hexdigest()
    return {
        "stage_leaf": f".reqspindle-stage-{prefix}-{nonce}",
        "backup_leaf": f".reqspindle-backup-{prefix}-{nonce}",
        "association_leaf": f".reqspindle-owner-{prefix}",
    }


def _binding(plan, root, record):
    JOURNAL.validate(record)
    plan.recheck()
    suffix = (*plan.ancestors[-1].path.relative_to(plan.anchor.path).parts, *plan.remaining)
    if record["destination_suffix"] != list(suffix) or record["active_leaf"] != suffix[-1]:
        raise UnsafeDestination("Journal destination suffix does not bind to its physical anchor")
    if record["anchor"] != identity_for_handle(plan.anchor.descriptor).wire():
        raise UnsafeDestination("Journal anchor identity changed")
    if record["root"] != identity_for_handle(root.descriptor).wire():
        raise UnsafeDestination("Journal project root identity changed")
    for key, name in control_leaves(suffix[-1], record["nonce"]).items():
        if record[key] != name or name == suffix[-1]:
            raise UnsafeDestination("Journal control path does not bind to the transaction")
    if record["parent"] is not None:
        if len(plan.remaining) != 1 or record["parent"] != identity_for_handle(
            plan.ancestors[-1].descriptor
        ).wire():
            raise UnsafeDestination("Journal destination parent identity changed")
    if record["phase"] != "staging" and any(
        record[key] is None for key in ("parent", "stage_identity", "new_manifest_digest")
    ):
        raise UnsafeDestination("Journal phase lacks prepared state")
    return journal_leaf(suffix)


def read_bound_journal(plan, root, name):
    """Read canonical intent and verify exact binding before any recovery actions."""
    record, _ = _read_bound_journal(plan, root, name)
    return record


def _read_bound_journal(plan, root, name):
    if (name != journal_leaf((*plan.ancestors[-1].path.relative_to(plan.anchor.path).parts,
                              *plan.remaining))
            or not _exact_lookup(plan.anchor, name)):
        raise UnsafeDestination("Discovered journal name does not bind to the destination")
    with plan.anchor.file(name) as (source, before):
        if (before.st_nlink != 1 or before.st_uid != os.geteuid()
                or before.st_mode & (0o077 | stat.S_ISUID | stat.S_ISGID)
                or before.st_size > MAX_TREE_BYTES):
            raise UnsafeDestination("Journal is not a protected regular record")
        raw = source.read(before.st_size + 1)
        after = os.fstat(source.fileno())
        bound = plan.anchor.stat(name)
        if (len(raw) != before.st_size or not os.path.samestat(before, bound)
                or before.st_ctime_ns != after.st_ctime_ns or before.st_ctime_ns != bound.st_ctime_ns):
            raise UnsafeDestination("Journal changed during readback")
    record = json_value(read_json(raw))
    if render_json(record) != raw or _binding(plan, root, record) != name:
        raise UnsafeDestination("Journal is not the bound canonical record")
    return record, before


def publish_initial_intent(plan, root, record):
    """Publish a fully flushed intent without overwriting existing recovery authority."""
    name = _binding(plan, root, record)
    if (record["phase"] != "staging" or record["allocations"] or record["created_parents"]
            or record["stage_identity"] is not None or record["new_manifest_digest"] is not None):
        raise UnsafeDestination("Initial journal must precede allocation and verification")
    if _exact_lookup(plan.anchor, name):
        raise FileExistsError(name)
    temporary = _flush_intent(plan, record)
    plan.recheck()
    rename_exclusive(plan.anchor, temporary, name)
    os.fsync(plan.anchor.descriptor)
    return name


def _flush_intent(plan, record):
    return flush_private_record(plan.anchor, record)


def flush_private_record(directory, record):
    temporary = ".reqspindle-intent-" + secrets.token_hex(16)
    raw = render_json(record)
    if len(raw) > MAX_TREE_BYTES:
        raise UnsafeDestination("Canonical journal exceeds the maximum managed tree size")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory.descriptor)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
        stream.flush()
        if sys.platform == "darwin":
            import fcntl

            fcntl.fcntl(stream.fileno(), fcntl.F_FULLFSYNC)
        else:
            os.fsync(stream.fileno())
    return temporary


def _check_successor(current, updated):
    if (any(current[key] != updated[key] for key in _FIXED)
            or updated["phase"] not in _NEXT_PHASES[current["phase"]]):
        raise UnsafeDestination("Journal update changes the transaction or skips a phase")
    for key in ("parent", "stage_identity", "new_manifest_digest", "new_association"):
        if (current[key] is not None or current["phase"] != "staging") and current[key] != updated[key]:
            raise UnsafeDestination("Journal update changes established identities")
    for key in ("created_parents", "owned_stage_entries"):
        previous = current[key]
        if (updated[key][:len(previous)] != previous
                or (current["phase"] != "staging" and updated[key] != previous)):
            raise UnsafeDestination("Journal update changes established ownership")
    if (updated["phase"] != "cleanup" and updated["cleanup_inventory"]
            != current["cleanup_inventory"]):
        raise UnsafeDestination("Cleanup inventory requires a durable cleanup transition")

    before, after = current["allocations"], updated["allocations"]
    if current["phase"] != "staging":
        if before != after:
            raise UnsafeDestination("Prepared journal allocations are immutable")
        return
    if not len(before) <= len(after) <= len(before) + 1:
        raise UnsafeDestination("Journal allocations must be recorded one at a time")
    if len(after) > len(before) and (
        after[:-1] != before or after[-1]["state"] != "intent" or after[-1]["identity"] is not None
        or (before and before[-1]["state"] != "published")
    ):
        raise UnsafeDestination("New allocation requires its own unbound intent")
    if len(after) == len(before) and before:
        if before[:-1] != after[:-1]:
            raise UnsafeDestination("Earlier journal allocations are immutable")
        previous, candidate = before[-1], after[-1]
        if previous != candidate:
            step = _ALLOCATION_STATES.index(previous["state"]) + 1
            if (step >= len(_ALLOCATION_STATES) or candidate["state"] != _ALLOCATION_STATES[step]
                    or candidate["identity"] is None
                    or (previous["identity"] is not None and candidate["identity"] != previous["identity"])
                    or any(previous[k] != candidate[k] for k in ("parent", "temp_leaf", "final_leaf", "purpose"))):
                raise UnsafeDestination("Journal allocation skips a reservation transition")
    if updated["phase"] == "prepared" and (before != after or any(
        item["state"] != "published" for item in after
    )):
        raise UnsafeDestination("All allocations must be committed before preparation")


def advance_journal(plan, root, expected, updated):
    """Flush and atomically replace only the exact prior journal under exclusion."""
    name = _binding(plan, root, updated)
    current, _ = _read_bound_journal(plan, root, name)
    if render_json(current) != render_json(expected):
        raise UnsafeDestination("Journal no longer matches the expected checkpoint")
    _check_successor(current, updated)
    temporary = _flush_intent(plan, updated)
    # Re-read after the potentially blocking file flush and keep the last
    # verified identity bound to the exact name until the namespace update.
    reread, observed = _read_bound_journal(plan, root, name)
    if render_json(reread) != render_json(expected):
        raise UnsafeDestination("Journal changed before its replacement")
    plan.recheck()
    named = plan.anchor.stat(name)
    if (not os.path.samestat(named, observed) or named.st_ctime_ns != observed.st_ctime_ns
            or named.st_nlink != 1):
        raise UnsafeDestination("Journal entry changed before its replacement")
    os.replace(temporary, name, src_dir_fd=plan.anchor.descriptor, dst_dir_fd=plan.anchor.descriptor)
    os.fsync(plan.anchor.descriptor)
    return name
