"""Exact project ownership checks for verified managed destinations."""

from ..schema import portal_schema, validator
from .destination import UnsafeDestination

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
