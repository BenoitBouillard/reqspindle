# ReqSpindle Agent Guide

## Work within the approved baseline

Read the project's configuration, applicable requirements, architecture and
decisions before editing. Treat human approval as explicit and project
specific. Propose draft changes for review, record the source and uncertainty
of each new fact, and surface missing information rather than inventing it.
Keep engineering artifacts in the configured scope and identify untracked and
ignored files. Respect the project's Git governance, including review,
commit, release and publication permissions.

## Make bounded changes

Adopt one bounded collection or subsystem at a time. Review upstream and
downstream impact before changing an ID, requirement, component or test.
Use canonical IDs and existing typed links between artifacts. Preserve
lifecycle states until the authorized human approval is recorded. Keep
complete obsolete records, their original IDs and their relevant links.

Current configured files are the only population for `reqspindle next-id`.
Its candidate is advisory and does not reserve anything. IDs absent from the
current files may already exist in other branches or history. Never reuse
historical IDs even when suggested. Coordinate among contributors and
parallel branches. Structural validation does not prove historical non-reuse.

## Leave reviewable evidence

Connect test-case definitions to requirements through typed verification links.
Keep those definitions separate from execution records, specifying revision,
environment, command, actual result and any unexecuted checks. Use validation
and a targeted check before review, and describe the scope and limits of the
work without asserting that empty or structurally valid input is complete
engineering. Use project-specific instructions to choose review and Git
actions. This guide applies independently of the editing environment.
