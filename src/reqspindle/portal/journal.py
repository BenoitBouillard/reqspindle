"""Canonical managed intent publication and physical-anchor binding."""

import os
import secrets
import stat
import sys
from hashlib import sha256

from ..report import render_json
from ..schema import portal_schema, validator
from .canonical import json_value, read_json
from .destination import UnsafeDestination, journal_leaf, rename_exclusive
from .inventory import MAX_TREE_BYTES
from .native_identity import identity_for_handle

_SCHEMA = portal_schema("managed-transaction-1")
JOURNAL = validator({"$ref": _SCHEMA["$id"] + "#/$defs/journal"})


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
    if name != journal_leaf((*plan.ancestors[-1].path.relative_to(plan.anchor.path).parts,
                             *plan.remaining)):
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
    return record


def publish_initial_intent(plan, root, record):
    """Publish a fully flushed intent without overwriting existing recovery authority."""
    name = _binding(plan, root, record)
    if (record["phase"] != "staging" or record["allocations"] or record["created_parents"]
            or record["stage_identity"] is not None or record["new_manifest_digest"] is not None):
        raise UnsafeDestination("Initial journal must precede allocation and verification")
    temporary = ".reqspindle-intent-" + secrets.token_hex(16)
    raw = render_json(record)
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=plan.anchor.descriptor)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
        stream.flush()
        if sys.platform == "darwin":
            import fcntl

            fcntl.fcntl(stream.fileno(), fcntl.F_FULLFSYNC)
        else:
            os.fsync(stream.fileno())
    plan.recheck()
    rename_exclusive(plan.anchor, temporary, name)
    os.fsync(plan.anchor.descriptor)
    return name
