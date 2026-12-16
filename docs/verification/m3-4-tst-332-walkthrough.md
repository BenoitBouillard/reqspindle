# RSP-TST-332 manual walkthrough — Engineering Guide, engineering documents

Human-executable procedure for the manual acceptance case
[RSP-TST-332](../../tests/acceptance/m3-4.yaml) (RSP-REQ-353). It has not been
executed by a human. Automated supporting evidence (`test_332_guide_example`) is
recorded in [the implementation record](m3-4-implementation.md) and does not
replace this procedure.

Use any POSIX shell with Git, Python 3.11+ and a browser. `$CANDIDATE` is the
reviewed commit; `$W` is an empty scratch directory. Record the actual
observation for every step marked **Record**.

## 1. Install the candidate and export the guide

```bash
git -C "$W" clone -q https://github.com/BenoitBouillard/reqspindle.git src
git -C "$W/src" checkout -q "$CANDIDATE"
python3 -m venv "$W/venv" && "$W/venv/bin/pip" install -q "$W/src"
"$W/venv/bin/reqspindle" --version
"$W/venv/bin/reqspindle" docs --output-dir "$W/guides"
"$W/venv/bin/reqspindle" docs --output-dir "$W/guides" --check
```

Expected: version `0.5.1`; `--check` reports every guide `current`.
**Record:** candidate SHA, version output, `--check` output.

Read section "Engineering documents" of `$W/guides/engineering-guide.md` in
full before continuing. The steps below follow its statements in order.

## 2. Whole-document and section references (init layout)

```bash
git init -q "$W/demo"
"$W/venv/bin/reqspindle" init --project "$W/demo" --name Demo --namespace DEMO
mkdir "$W/demo/docs/design"
printf '# Audit\n\n## Retention period\n\nKeep logs.\n\n## Café\n\n## Setup\n\n## Setup\n' > "$W/demo/docs/design/audit.md"
```

Replace `$W/demo/docs/requirements/requirements.yaml` with the guide's YAML
example, adapted as the guide instructs for an `init` project:

```yaml
schema_version: "0.3"
artifacts:
  - id: DEMO-REQ-001
    type: requirement
    title: Audit trail
    status: draft
    description: The service shall record every configuration change.
    documents:
      - ../design/audit.md
      - ../design/audit.md#retention-period
      - ../design/audit.md#caf%C3%A9
      - ../design/audit.md#setup-1
```

```bash
git -C "$W/demo" add -A && git -C "$W/demo" commit -qm demo
"$W/venv/bin/reqspindle" validate --project "$W/demo" --format json > "$W/v1.json"; echo $?
```

Expected: exit 0, `report_version` `0.5`, `status` `success`, no
`DOCUMENT_*` diagnostics (both `#caf%C3%A9` and the repeated-heading slug
`#setup-1` resolve, as the guide's heading convention states).
**Record:** exit code, `report_version`, diagnostic codes.

## 3. Diagnostics and their classification

Append these entries to `documents`, commit, and validate again:
`../design/audit.md#retention`, `../design/missing.md`,
`../../../outside.md`, `/etc/x.md`, `../design/audit.txt`.

Expected: exit 0 and `policy_compliance` unchanged. One
`DOCUMENT_SECTION_MISSING` (`#retention`, reason `section_missing`) and four
`DOCUMENT_REFERENCE_INVALID` with reasons `missing`, `outside_source`,
`invalid`, `invalid`, all `severity` `warning`. In JSON each has
`artifact_id` `DEMO-REQ-001`, the declaring file and `document.reference`
equal to the authored text. Text output (`--format text`) shows the file and
code.

Then set `config_version: "0.3"` in `reqspindle.yaml` and add:

```yaml
policies:
  DOCUMENT_SECTION_MISSING:
    severity: error
```

Expected: validation fails with only `CONFIG_INVALID` (document rules cannot be
configured). As a control, the same block naming `REQUIREMENT_WITHOUT_ORIGIN`
is accepted. Restore the original configuration afterwards.

Then replace `documents` by the scalar `../design/audit.md`. Expected:
`ARTIFACT_SCHEMA_INVALID`. Restore the list.

Then copy `audit.md` to `docs/architecture/audit.md`. Expected:
`MARKDOWN_INVALID`, as the guide warns for files matched by `include`.
Remove the copy.
**Record:** codes, reasons, exit codes for each variant.

## 4. Limits

```bash
python3 -c "import sys; sys.stdout.write('# Big\n' + 'x' * (1024*1024 - 6))" > "$W/demo/docs/design/edge.md"
python3 -c "import sys; sys.stdout.write('# Big\n' + 'x' * (1024*1024 - 5))" > "$W/demo/docs/design/over.md"
```

Reference both, commit and validate. Expected: `edge.md` (exactly 1 MiB)
resolves; `over.md` gives reason `limit`. Optionally save `audit.md` with a
UTF-8 BOM and observe reason `encoding`.
**Record:** reasons observed.

## 5. Portal rendering, links and restrictions

Add to `audit.md` a Mermaid fence, a table, a raw `<script>` line, an image
`![ok](../../images/ok.png)` and a link `[req](DEMO-REQ-001)`; add a PNG at
`images/ok.png` and, to `reqspindle.yaml`, `portal: {resources: {include:
[images/ok.png]}}` with `config_version` raised as the configuration guide
requires. Commit, then:

```bash
"$W/venv/bin/reqspindle" build --project "$W/demo" --output-dir "$W/portal"
python3 -m http.server -d "$W/portal" 8000
```

Open `http://localhost:8000/documents/index.html`. Expected: Documents list
and tree; the document page shows a table of contents, the diagram with its
controls, the table, the script as text, the image, a working link to
DEMO-REQ-001, and the declaring item with each selected section (and the
missing `#retention` marked unavailable without a section link). Header
search for `Retention` opens the Search page with the document listed.
**Record:** screenshot or notes per observation; any external request seen in
the browser's network panel (expected: none).

## 6. Multi-source confinement (optional if covered by review)

Create two `federated-source` projects referenced by a `federated-project`
as in the configuration guide; from the first, reference
`../../second/docs/x.md`. Expected: `DOCUMENT_REFERENCE_INVALID` with reason
`outside_source`.

## 7. Publication

Edit `audit.md` without committing and run `build` with `--allow-dirty`.
Expected: build succeeds; publication reasons include
`DOCUMENT_NOT_COMMITTED`; the document page states that the committed match
is not established.
**Record:** publication reasons.

## Outcome to record

Reviewer, date, environment, candidate SHA, per-step observations, and a
verdict: guidance accurate and examples work as documented, or the list of
discrepancies.
