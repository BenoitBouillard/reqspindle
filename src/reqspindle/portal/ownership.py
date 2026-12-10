"""Exact project ownership checks for verified managed destinations."""

import os

from ..report import render_json
from ..schema import portal_schema, validator
from .destination import UnsafeDestination, _exact_lookup, check_bound_name

_SCHEMA = portal_schema("managed-transaction-1")
ASSOCIATION = validator({"$ref": _SCHEMA["$id"] + "#/$defs/association"})


def _has_continuity(identity):
    return identity["platform"] == "windows" or identity["birth_ns"] is not None


def make_local_association(*, project_id, project, source, root, parent, active, leaf, manifest_digest):
    """Build the private local entitlement only when exact continuity is available."""
    if (project_id is not None or not project or not source or not all(
        _has_continuity(identity) for identity in (root, parent, active)
    ) or len({identity["platform"] for identity in (root, parent, active)}) != 1):
        return None
    data = {"association_version": 1, "root": root, "parent": parent, "active": active,
            "leaf": leaf, "project": project, "source": source, "manifest_digest": manifest_digest}
    ASSOCIATION.validate(data)
    return data


def check_replacement_owner(*, prior_manifest, prior_association, project_id,
                            project, source, root, parent, active, leaf, manifest_digest):
    """Reject unauthorized replacement without attempting to adopt existing bytes."""
    if prior_manifest is None:
        if prior_association is not None:
            raise UnsafeDestination("Association does not have a verified managed destination")
        return
    ownership = prior_manifest["ownership"]
    previous_id = ownership["project_id"]
    if project_id is not None or previous_id is not None:
        if project_id is None or project_id != previous_id or prior_association is not None:
            raise UnsafeDestination("Active managed destination belongs to a different project")
        return

    if prior_association is None:
        raise UnsafeDestination("Legacy managed destination lacks a verified local association")
    ASSOCIATION.validate(prior_association)
    if ownership["project_key"] != {"project": project, "source": source}:
        raise UnsafeDestination("Legacy managed destination has a different logical project key")
    implied = make_local_association(
        project_id=project_id, project=project, source=source, root=root, parent=parent,
        active=active, leaf=leaf, manifest_digest=manifest_digest,
    )
    if implied is None or implied != prior_association:
        raise UnsafeDestination("Legacy managed destination lacks exact physical continuity")


def read_protected_association(parent, leaf, old, new):
    if not _exact_lookup(parent, leaf):
        return None, None
    alternatives = tuple(render_json(record) for record in (old, new) if record is not None)
    if not alternatives:
        raise UnsafeDestination("Unknown association occupies the reserved name")
    limit = max(map(len, alternatives))
    with parent.file(leaf) as (stream, info):
        if (info.st_uid != os.geteuid() or info.st_mode & 0o7077 or info.st_nlink != 1
                or info.st_size > limit):
            raise UnsafeDestination("Association record is not a protected known file")
        raw = stream.read(limit + 1)
        if raw not in alternatives or os.fstat(stream.fileno()).st_ctime_ns != info.st_ctime_ns:
            raise UnsafeDestination("Association bytes differ from the journal")
    check_bound_name(parent, leaf, info)
    return raw, info
