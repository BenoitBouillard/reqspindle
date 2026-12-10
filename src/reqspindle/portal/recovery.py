"""Classify journal lag using verified identities before any recovery mutation."""

from dataclasses import dataclass
from enum import Enum


class Entry(Enum):
    ABSENT = "absent"
    PRIOR = "prior_exact"
    STAGED = "staged_exact"
    STAGE_OWNED = "stage_owned_all_entries"
    STAGE_DAMAGED = "stage_identity_matches_bytes_changed"
    CLEANUP_SUBSET = "cleanup_expected_subset"
    FOREIGN = "foreign_or_uncertain"


class Association(Enum):
    PRIOR = "prior"
    NEXT = "next"
    BOTH = "prior_and_next"
    FOREIGN = "foreign_or_uncertain"


class RecoveryAction(Enum):
    HOLD = "preserve_all_candidates"
    ABANDON_STAGE = "remove_verified_stage_and_clear_journal"
    RESTORE_PRIOR = "restore_verified_prior_without_clobber"
    QUARANTINE = "record_then_quarantine_known_failed_stage"
    RESTORE_ASSOCIATION = "restore_and_verify_prior_association"
    COMMIT_ASSOCIATION = "commit_and_verify_next_association"
    CLEANUP = "remove_only_verified_obsolete_entries"


@dataclass(frozen=True)
class ObservedTransaction:
    active: Entry
    stage: Entry
    backup: Entry
    association: Association


def choose_recovery(record, observed: ObservedTransaction) -> RecoveryAction:
    """Choose one next action, pending another identity check under exclusion."""
    phase = record["phase"]
    prior_exists = record["previous"]["state"] != "absent"
    prior = Entry.PRIOR if prior_exists else Entry.ABSENT
    active, stage, backup, association = (
        observed.active, observed.stage, observed.backup, observed.association,
    )
    if Entry.FOREIGN in {active, stage, backup} or association == Association.FOREIGN:
        return RecoveryAction.HOLD
    old_association = association in {Association.PRIOR, Association.BOTH}
    new_association = association in {Association.NEXT, Association.BOTH}
    expected_backup = Entry.PRIOR if prior_exists else Entry.ABSENT

    if phase == "restoring" and stage in {Entry.STAGED, Entry.STAGE_DAMAGED, Entry.ABSENT}:
        if prior_exists and active == Entry.ABSENT and backup == Entry.PRIOR:
            return RecoveryAction.RESTORE_PRIOR
        if active == prior and backup == Entry.ABSENT:
            return RecoveryAction.RESTORE_ASSOCIATION

    if phase in {"staging", "prepared", "old_saved"} and old_association:
        verified_stage = {Entry.STAGED}
        if phase == "staging":
            verified_stage |= {Entry.STAGE_OWNED, Entry.ABSENT}
        if active == prior and backup == Entry.ABSENT and stage in verified_stage:
            return RecoveryAction.ABANDON_STAGE
        if (phase in {"prepared", "old_saved"} and prior_exists and active == Entry.ABSENT
                and backup == Entry.PRIOR and stage == Entry.STAGED):
            return RecoveryAction.RESTORE_PRIOR

    if phase in {"old_saved", "new_installed"} and stage == Entry.ABSENT and backup == expected_backup:
        if active == Entry.STAGED:
            return RecoveryAction.COMMIT_ASSOCIATION
        if phase == "new_installed" and active == Entry.STAGE_DAMAGED:
            return RecoveryAction.QUARANTINE

    if (phase in {"association_committed", "cleanup"} and active == Entry.STAGED
            and stage == Entry.ABSENT and new_association):
        if backup == expected_backup or (phase == "cleanup" and prior_exists and backup in {
            Entry.CLEANUP_SUBSET, Entry.ABSENT,
        }):
            return RecoveryAction.CLEANUP

    return RecoveryAction.HOLD
