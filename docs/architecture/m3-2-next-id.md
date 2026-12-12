# M3.2 candidate identifier discovery

M3.2-20 approved after targeted independent review. See the [amendment record](../reviews/m3-2-20-next-id-amendment.md) and [owner approval](../reviews/m3-2-20-approval.md).

## Eligibility (REQ-207, 208, 220, 221)

Read the fixed root `reqspindle.yaml` of the selected project directory using the supported single-source engineering configuration. Use its authorized namespace and include patterns. Require explicit namespace selection when several are configured. Select one supported artifact type using canonical names and prefixes from [the data model](data-model.md).

Inspect existing regular `.yaml` and `.md` files selected by the configured case-sensitive, segment-based discovery rules. Count each logical path once. Files selected by includes participate regardless of Git tracking or ignore rules. Exclude paths with a `.git` segment (case-insensitive) from inspection. Apply safe-segment and confined filesystem checks to matched paths. The presence, absence or form of a nested `.git` marker does not affect admission or the result. The project directory can be used outside Git.

Use strict UTF-8, strict YAML and supported artifact envelopes. An empty YAML bundle is valid. Markdown requires exactly one supported artifact envelope. Count only canonical string IDs declared in record `id` fields with the requested namespace and type prefix, regardless of lifecycle, authored type or unrelated semantic errors. Repeated IDs contribute the same maximum. Ignore missing or noncanonical IDs and mentions in other fields or prose. Refuse when syntax, encoding, duplicate keys, unsupported schema version or an invalid envelope prevents reliable declaration extraction.

Return the maximum exact numeric suffix plus one with a minimum width of three digits. Return 001 for an empty matching population. Gaps remain unused by the algorithm.

## Completeness and safety

Use anchored, no-follow access to the project root and relevant ancestors and regular files. Reject unsafe paths, symlinks, junctions/reparse points, special files and ambiguous identities in the required population. Read only the fixed configuration and selected artifact files. Fail closed on unsafe or unreadable required inputs, unreliable envelopes, resource exhaustion or detected relevant changes. Before returning a candidate, repeat confined discovery and verify root/configuration identities, relevant candidate path and file identities, and configuration and artifact bytes against the original observations. This check can detect additions, removals, replacement and content changes, including same-size edits. Concurrent changes that escape observation remain possible.

The command is offline and read-only and has no Git prerequisite or invocation. Report the scope, completeness and refusal reason per [CLI](m3-2-cli.md). A candidate is advisory and supplies no reservation or historical/global non-reuse guarantee. IDs absent from configured project files may exist elsewhere, including other branches and historical revisions. Contributors retain complete obsolete records with their original IDs, avoid historical reuse and coordinate allocation across branches and with parallel contributors. Structural validation alone cannot establish historical non-reuse.
