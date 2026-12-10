"""RSP-TST-059 occupied destination ownership and D52 boundaries."""

import json
from pathlib import Path

import pytest

from reqspindle.portal.destination import UnsafeDestination
from reqspindle.portal.ownership import check_replacement_owner, make_local_association

FIXTURE = (Path(__file__).resolve().parents[2] /
           "docs/planning/m3-implementation/fixtures/managed-transaction-1.valid.json")
PORTAL_ID = "12345678-0000-4000-8000-000000000001"


def inputs():
    record = json.loads(FIXTURE.read_bytes())
    common = {key: value for key, value in record.items() if key != "association_version"}
    previous = {"ownership": {"project_id": None, "project_key": {"project": "Example", "source": "example"}}}
    return {**common, "project_id": None, "prior_manifest": previous, "prior_association": record}


@pytest.mark.parametrize("changed", ["root", "parent", "active", "leaf", "manifest_digest"])
def test_no_id_replacement_requires_exact_local_physical_continuity(changed):
    approved = inputs()
    check_replacement_owner(**approved)
    value = approved[changed]
    if isinstance(value, dict):
        approved[changed] = {**value, "inode": "999"}
    else:
        approved[changed] = "f" * 64 if changed == "manifest_digest" else "changed"
    with pytest.raises(UnsafeDestination, match="physical continuity"):
        check_replacement_owner(**approved)


def test_d52_replacement_requires_explicit_matching_project_identity():
    approved = inputs()
    approved.update(project=None, source=None, project_id=PORTAL_ID, prior_association=None,
                    prior_manifest={"ownership": {"project_id": PORTAL_ID}})
    check_replacement_owner(**approved)
    with pytest.raises(UnsafeDestination):
        check_replacement_owner(**{**approved, "project_id": None})
    assert make_local_association(**{key: value for key, value in approved.items()
                                     if not key.startswith("prior_")}) is None
