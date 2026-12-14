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

## Decision needed

Review a bounded inspection design that preserves isolated Git execution,
released eligibility and accurate cleanliness while enforcing cessation on
selected artifact reads. In particular, determine where to establish
selection and charge worktree reads when the current inspection derives
eligibility and cleanliness together in the mirror. Counting only the final
parser input would leave the earlier copy path unbounded. Charging every
mirrored file as an admitted artifact would change which inputs consume the
approved budget. Either change also needs controlled evidence for later
sources, competing failure classes and preservation of Git isolation.

Work package 1 remains open pending resolution of the inspection boundary.
The authorization and approved specification are unchanged.
