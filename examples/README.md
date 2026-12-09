# Example projects

## Minimal local project

[The minimal project](minimal/) includes one YAML use case and one Markdown requirement linked by `addresses`. It is the proposed M1 positive acceptance input. Copy the contents to a temporary directory, initialize and commit them in an independent Git repository, then pass the copied `reqspindle.yaml` to the validator once implemented. Use an isolated copy because the checked-in example is a directory inside the ReqSpindle Git repository.

## ApiScale reference layout

[The ApiScale collection](apiscale/) models independent system, server and firmware repositories. Its configuration sits next to the repository roots. Copy the directory to a temporary location and initialize and commit the contents of each of the three source folders as its own Git repository for a synthetic exercise. The system describes a weighing operation, the server holds a derived software requirement and the firmware holds a derived embedded requirement and a draft bench test. The project configuration illustrates cross-repository collection planned for M5 and exercised with ApiScale in M6.

The example uses invented artifacts and isolated namespaces. The hardware execution entry is illustrative data with a synthetic revision and evidence URL. It does not record an actual test or contribute evidence to ReqSpindle. Real ApiScale repository coordinates and revisions require review.

## M1 vocabulary and report contracts

[The all-types fixture](all-types/) contains all ten artifact types and every allowed endpoint combination. Copy it into an independent temporary Git worktree for acceptance. Its evidence URL and release pin are synthetic; validation checks their structure without resolving either one. [Normative report examples](reports/) cover public exit statuses 0, 1 and 2. M1 rejects the multi-source ApiScale configuration with `SOURCE_COUNT_UNSUPPORTED`.
