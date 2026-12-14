# M5 Git inspection feasibility finding

Work package 1 needs a decision on the interaction between isolated Git
inspection and the federation-wide read limits. RSP-REQ-260 and RSP-REQ-273
and their acceptance checks RSP-TST-249 and RSP-TST-262 require bounded
collection and observable read cessation. The approved detailed design
reuses isolated inspection before artifact discovery.

The released `git_source.inspect` populates a disposable worktree to obtain
eligibility and cleanliness. For tracked regular files,
`populate_index_snapshot` calls `copy_regular`, which streams the checkout
file into the mirror without consulting the artifact byte or count budget.
`engine.discover_paths` and the bounded artifact reader run later. Selected
tracked artifacts can therefore be copied in full before the artifact
discovery or read path has a chance to enforce its limit.

## Controlled check

On Codex Cloud Linux x86_64 with Python 3.12.14, used installed ReqSpindle
0.4.0 from `c49e03b7f28cfd133aa9cf4b1ed8017d93e5275b` and an ordinary clone of
the M5 authorization revision with the UC-006 change applied. Opened the
checkout with `filesystem.anchor_directory`, wrapped
`git_source.copy_regular` to count YAML and Markdown files copied into the
worktree mirror, and patched `filesystem.FILE_COUNT` to one. Called the
released `engine.inspect_source` followed by `engine.discover_paths`.
Inspection copied 283 such files (2,609,941 bytes) before discovery rejected
the selected population with `INPUT_COUNT_LIMIT`. The reduced count exercises
the existing discovery threshold. This check is feasibility evidence and
does not exercise the future federation collector or satisfy M5 acceptance.

## Disposition

Independent technical review confirmed the finding. The owner directed work
to continue using separate isolated eligibility and cleanliness phases under
the existing approved specification.

The federated collector prepares eligibility with isolated Git using metadata,
safe filenames and ignore/attribute inputs. It admits the selected file count,
checks the byte limits before content reads and reuses bounded tracked artifact
bytes in the isolated worktree. Only the finishing phase reads remaining tracked
contents for cleanliness. Budget exhaustion leaves cleanliness unknown on the
affected source and skips later admissible sources.

The controlled checks in `tests/m5/test_collection.py` observe selected content
reads directly at the shared count and byte limits, check later unattempted
states and mixed failure precedence, compare eligibility and cleanliness with
released inspection, assert the Git process isolation boundary, and replace a
root between discovery and the first bounded read. The installed-wheel run on
Cloud Linux with Python 3.12.14 passed all five checks. The combined run with
the targeted M2 and M3.2 checks reported 133 passed and two skipped. These
checks establish this implementation boundary's feasibility. Candidate
acceptance remains separate.
