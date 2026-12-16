# RSP-TST-332 manual walkthrough — Engineering Guide, engineering documents

Human-executable procedure for the manual acceptance case
[RSP-TST-332](../../tests/acceptance/m3-4.yaml) (RSP-REQ-353). Executed on 2026-12-16; results in
[the implementation record](m3-4-implementation.md#rsp-tst-332-manual-execution). Automated supporting evidence (`test_332_guide_example`) is
recorded in [the implementation record](m3-4-implementation.md) and does not
replace this procedure.

Use any POSIX shell with Git, Python 3.11+ (`python3 --version`) and a browser. `$CANDIDATE` is the
reviewed commit; `$W` is an empty scratch directory. Record the actual
observation for every step marked **Record**.

## 1. Install the candidate and export the guide

Set both variables first, in the same shell session as every later step
(replace the SHA with the candidate under review):

```bash
CANDIDATE=de855b4509c61c98a5e92a20aca7efa418dd21fe
W="$(cd "$(mktemp -d)" && pwd -P)"  # physical path: macOS /var is a symlink, and ReqSpindle refuses redirected destinations
echo "$W"
```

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

Add five invalid references below the four valid ones, commit and validate:

```bash
cat >> "$W/demo/docs/requirements/requirements.yaml" <<'YAML'
      - ../design/audit.md#retention
      - ../design/missing.md
      - ../../../outside.md
      - /etc/x.md
      - ../design/audit.txt
YAML
git -C "$W/demo" add -A && git -C "$W/demo" commit -qm "invalid references"
"$W/venv/bin/reqspindle" validate --project "$W/demo" --format json > "$W/v2.json"; echo "exit $?"
python3 -c "import json; d=json.load(open('$W/v2.json')); print(d['report_version'], d['status'], d['policy_compliance']); [print(x['code'], x['severity'], x['artifact_id'], x['document']['reference'], x['document']['reason']) for x in d['diagnostics'] if 'document' in x]"
```

`../../../outside.md` goes three levels up from `docs/requirements/` and so
leaves the project.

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

Create a document of exactly 1 MiB and one of 1 MiB + 1 byte, reference both,
commit and validate:

```bash
python3 -c "import sys; sys.stdout.write('# Big\n' + 'x' * (1024*1024 - 6))" > "$W/demo/docs/design/edge.md"
python3 -c "import sys; sys.stdout.write('# Big\n' + 'x' * (1024*1024 - 5))" > "$W/demo/docs/design/over.md"
cat >> "$W/demo/docs/requirements/requirements.yaml" <<'YAML'
      - ../design/edge.md
      - ../design/over.md
YAML
git -C "$W/demo" add -A && git -C "$W/demo" commit -qm "limits"
"$W/venv/bin/reqspindle" validate --project "$W/demo" --format json > "$W/v4.json"; echo "exit $?"
python3 -c "import json; d=json.load(open('$W/v4.json')); [print(x['code'], x['document']['reference'], x['document']['reason']) for x in d['diagnostics'] if 'document' in x and 'design/' in x['document']['reference'] and ('edge' in x['document']['reference'] or 'over' in x['document']['reference'])]"
```

Expected: exit 0; `over.md` gives reason `limit`; `edge.md` (exactly 1 MiB)
has no diagnostic. Optionally save `audit.md` with a UTF-8 BOM and observe
reason `encoding`.
**Record:** reasons observed.

## 5. Portal rendering, links and restrictions

Append rich content to `audit.md`, add a PNG authorized by
`portal.resources.include` (which needs `config_version: '0.3'`), commit:

````bash
cat >> "$W/demo/docs/design/audit.md" <<'MD'

## Rendering

```mermaid
flowchart LR
  Change --> Audit
```

| Event | Kept |
| ----- | ---- |
| change | 1 year |

<script>alert("inline")</script>

![retention chart](../../images/ok.png)

See [the requirement](DEMO-REQ-001).
MD
mkdir -p "$W/demo/images"
python3 -c "import struct,zlib,sys; c=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); raw=b''.join(b'\x00'+b'\x20\x40\xa0'*40 for _ in range(30)); sys.stdout.buffer.write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',40,30,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))" > "$W/demo/images/ok.png"
sed -i.bak "s/^config_version: .*/config_version: '0.3'/" "$W/demo/reqspindle.yaml" && rm "$W/demo/reqspindle.yaml.bak"
printf 'portal:\n  resources:\n    include: [images/ok.png]\n' >> "$W/demo/reqspindle.yaml"
git -C "$W/demo" add -A && git -C "$W/demo" commit -qm "rendering"
````

Build (into an empty destination) and serve:

```bash
rm -rf "$W/portal"
"$W/venv/bin/reqspindle" build --project "$W/demo" --output-dir "$W/portal"; echo "exit $?"
python3 -m http.server -d "$W/portal" 8000
```

Open `http://localhost:8000/documents/index.html`. Expected: Documents list
and tree; the document page shows a table of contents, the diagram with its
controls, the table, the script as text, the image, a working link to
DEMO-REQ-001, and the declaring item with each selected section (and the
missing `#retention` marked unavailable without a section link). Diagrams
render when scrolled into view. Header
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
