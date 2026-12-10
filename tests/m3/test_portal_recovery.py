"""RSP-TST-059 recovery branch controls; no filesystem durability claim."""

import pytest

from reqspindle.portal.recovery import Association, Entry, ObservedTransaction, RecoveryAction, choose_recovery


@pytest.mark.parametrize(("phase", "prior", "active", "stage", "backup", "association", "action"), [
    ("staging", "managed", Entry.PRIOR, Entry.FOREIGN, Entry.ABSENT, Association.PRIOR, RecoveryAction.HOLD),
    ("prepared", "managed", Entry.PRIOR, Entry.STAGED, Entry.ABSENT, Association.PRIOR,
     RecoveryAction.ABANDON_STAGE),
    ("prepared", "managed", Entry.ABSENT, Entry.STAGED, Entry.PRIOR, Association.PRIOR,
     RecoveryAction.RESTORE_PRIOR),
    ("old_saved", "managed", Entry.FOREIGN, Entry.STAGED, Entry.PRIOR, Association.PRIOR, RecoveryAction.HOLD),
    ("old_saved", "managed", Entry.STAGED, Entry.ABSENT, Entry.PRIOR, Association.PRIOR,
     RecoveryAction.COMMIT_ASSOCIATION),
    ("new_installed", "managed", Entry.STAGE_DAMAGED, Entry.ABSENT, Entry.PRIOR, Association.PRIOR,
     RecoveryAction.QUARANTINE),
    ("restoring", "managed", Entry.PRIOR, Entry.STAGE_DAMAGED, Entry.ABSENT, Association.NEXT,
     RecoveryAction.RESTORE_ASSOCIATION),
    ("new_installed", "managed", Entry.STAGE_DAMAGED, Entry.ABSENT, Entry.FOREIGN, Association.PRIOR,
     RecoveryAction.HOLD),
    ("cleanup", "managed", Entry.STAGED, Entry.ABSENT, Entry.CLEANUP_SUBSET, Association.NEXT,
     RecoveryAction.CLEANUP),
    ("cleanup", "managed", Entry.STAGED, Entry.ABSENT, Entry.FOREIGN, Association.NEXT, RecoveryAction.HOLD),
    ("old_saved", "absent", Entry.ABSENT, Entry.STAGED, Entry.ABSENT, Association.BOTH,
     RecoveryAction.ABANDON_STAGE),
    ("old_saved", "empty", Entry.ABSENT, Entry.STAGED, Entry.PRIOR, Association.BOTH,
     RecoveryAction.RESTORE_PRIOR),
])
def test_recovery_only_authorizes_the_exact_observed_arrangement(phase, prior, active, stage, backup,
                                                               association, action):
    record = {"phase": phase, "previous": {"state": prior}}
    observed = ObservedTransaction(active, stage, backup, association)
    assert choose_recovery(record, observed) == action
