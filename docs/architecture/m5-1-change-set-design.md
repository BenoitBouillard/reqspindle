# M5.1 — Engineering Change Set detailed design (0.1)

Status: draft design under owner-agreed A17–A24. Governing [functional contract](m5-1-change-sets.md), REQ-317–333 and TST-304–314. The [JSON Schema](m5-1-change-set-0.1.schema.json) is a design-only proposal syntax schema, not a released runtime capability. Existing artifact/config schemas and requirements are unchanged.

## Envelope and decoding

Accept one UTF-8 YAML or JSON document, with the same JSON-compatible data model. Maximum raw input 1 MiB (1,048,576 bytes), at most 500 operations, at least one operation. Reuse released safe decoding and parsing controls, including maximum nesting depth 50, duplicate keys, aliases/anchors, unsupported tags, ambiguous/non-JSON scalar types, multiple documents and invalid encoding rejection. JSON duplicate keys and nonfinite numbers are also rejected. No implicit coercion; require exact string version "0.1", dispatch supported version before validating operations, reject unknown fields and null where not expressly allowed. No evaluation of authored strings. Title is optional descriptive nonblank text, not authority. Base requires the exact project name and snapshot_id (sha256: plus 64 lowercase hex characters); neither is a path or a credential. Only a complete coherent closed reference can be eligible. Compare against independently selected project, sources and document authorization; never take authority from the proposal.

## Operation syntax

| Operation | Required members | Optional members |
| --- | --- | --- |
| create_artifact | operation, temporary_id, namespace, type, fields | none |
| update_artifact | operation, id, at least one of set/remove | set and/or remove |
| add_relationship | operation, source, type, target | none |
| remove_relationship | operation, source, type, target | none |

Every object is closed. Temporary IDs are case-sensitive ASCII matching @ followed by an alphanumeric and then zero or more alphanumerics, underscores or hyphens; total length <=64 including @. Unique across the proposal regardless of namespace or type. Canonical IDs use released exact syntax and type checking, never trim/case-fold. Update id is an existing canonical ID only; new records receive all authored fields via create, and relationships separately. Relationship endpoints may refer to a declared temporary ID or a canonical ID already present in the reference; do not treat a guessed future canonical ID as a temporary reference. Only nine existing typed relationship names are admitted; validate source/target type, cardinality, ownership and endpoint existence using existing semantics. Test_execution and release are read-only source records, including edge changes; a valid existing read-only target is allowed only if its edge type permits it.

### Fields

Common mutable fields: title, description (required), body, tags (optional). Type-specific fields:

| Type | Additional required | Additional optional |
| --- | --- | --- |
| actor / use_case / component / interface / decision | none | none |
| requirement | none | milestone |
| test_case | method, level, steps, expected | milestone, implementation_refs (0.2 only) |
| risk | severity | none |

The syntax schema is derived from the released artifact 0.1 and 0.2 field definitions; it permits their union for proposal syntax because selected destination version is independently supplied. During planning validate the chosen actual schema version and apply its complete predicates, including portable implementation-reference path/selector rules. A descriptive implementation_refs.path is authored metadata, not a destination path or permission to access it. ID, type, status, disposition and relationships cannot appear in fields/set/remove. Create automatically receives draft status and proposed disposition for decisions. Relationships are assembled solely by edge operations before final validation. Preserve original envelope version on update. For a new file, use independently selected 0.1 or 0.2, proposed default 0.1 consistent with the existing baseline; an existing YAML bundle retains its actual version. Markdown body remains body text, not front matter. The exact serialization approach is a later design item.

Set replaces whole values, remove deletes named optional fields; omission preserves fields. Empty set/remove is rejected; at least one nonempty action required. Removing an already absent optional field is a no-op. A field in both set and remove is rejected even if equivalent. Required fields cannot be removed, and null is not a removal. No duplicate or competing updates for one artifact. All type-specific required fields must be present on creation; final validation includes relationships required by artifact schema and cardinality (e.g. at least one verifies for a test). Unknown field names and incompatible selected versions reject. Do not silently downgrade 0.2 fields or migrate envelopes.

### Resolution and order

Validate syntax and collect all declared creations before resolving references. Reject unknown or duplicate temporary IDs, existing canonical references missing in the reference, duplicate or contradictory edge operations and conflicting field operations before mutation. For each owned namespace/type, enumerate current configured files using the existing next-id inspection, including ignored declarations and obsolete records. Refuse incomplete inspection. Sort creations lexicographically by exact namespace, artifact type string and temporary ID (Unicode code-point ordering, all temporary IDs ASCII), allocate successive candidates using the released next-id rule with already allocated candidates included. No reservation and no Git history traversal. Apply distinct field updates after creations, then distinct relationship changes; canonical sort for planning and reporting, not input-order overrides. An already-present add or absent remove on a valid authorized endpoint pair is a no-op; duplicates of the same requested edge are rejected, as are simultaneous add/remove. Validate all resulting records and canonical edges through existing engine. Preserve D23/D30 status/disposition behavior, including refusal of obsolete operations and effective revisions of rejected/superseded decisions.

## Trusted destination selection and validation

The proposal contains no file creation path, trusted source selection, schema-version selector, policy override or authorization. Select those separately through trusted CLI arguments or independently selected configuration; the exact CLI syntax and mapping are later design tasks. Existing records stay in their original authorized files. One writable repository, cross-source typed references only to existing authorized targets. New-file paths must not exist; adding to an existing file is allowed only for explicitly selected compatible YAML bundles. New untracked paths are eligible only if unignored and within configured collection selection; ignored untracked paths are excluded from collection even if considered by next-id. Simulate the same Git eligibility and membership without staging, and verify actual membership after application. The actual simulated collection must contain all intended records, with unrelated records unchanged, and the same released collection/validation semantics. No stage, commit, push or approval.

## Example

```yaml
change_set_version: "0.1"
title: Add engineering artifact consultation
base:
  project: ReqSpindle
  snapshot_id: "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
operations:
  - operation: create_artifact
    temporary_id: "@new-use-case"
    namespace: RSP
    type: use_case
    fields:
      title: Consult an engineering artifact
      description: Allows an engineer to consult an artifact.
  - operation: create_artifact
    temporary_id: "@new-requirement"
    namespace: RSP
    type: requirement
    fields:
      title: Artifact consultation
      description: ReqSpindle shall retrieve an artifact by exact ID.
  - operation: create_artifact
    temporary_id: "@new-test"
    namespace: RSP
    type: test_case
    fields:
      title: Retrieve an existing artifact
      description: Verify artifact retrieval.
      method: automated
      level: acceptance
      steps: [Request an existing artifact by ID.]
      expected: [The requested artifact is returned.]
  - operation: add_relationship
    source: "@new-use-case"
    type: involves
    target: RSP-ACT-001
  - operation: add_relationship
    source: "@new-requirement"
    type: addresses
    target: "@new-use-case"
  - operation: add_relationship
    source: "@new-test"
    type: verifies
    target: "@new-requirement"
```

The example fingerprint is synthetic; it does not identify a real reference or authorize application. This is a format example, not a recommendation to duplicate existing requirements.

## Validation layers and acceptance

1. Bounded safe decoding, exact version and JSON Schema syntax validation.
2. Reference, independent authority and selected envelope-version validation; operation conflicts, ID resolution and lifecycle rules.
3. Build a virtual result and validate complete collection/graph/policies with existing engine; compare complete blocking identity sets.
4. Present reviewed preview identity and independent apply check; no project writes at preview.

The JSON Schema alone does not establish semantic eligibility. TST-304–309 cover shape, allowed operations, type/version-specific fields, identifier/destination restrictions and lifecycle; TST-310–314 cover reference, preview, eligibility, application and recovery. No acceptance definitions changed. Proposed lexical temporary-ID grammar, absent-field removal no-op and default 0.1 envelope are detailed design choices subject to review; identity serialization, trusted destination mapping, preview report schema and native writes/recovery remain subsequent design tasks. No implementation authorization.
