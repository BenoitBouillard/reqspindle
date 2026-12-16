# RSP-TST-332 manual walkthrough — Engineering Guide, project documents

Human-executable procedure for the M3.5 step of the manual acceptance case
[RSP-TST-332](../../tests/acceptance/m3-4.yaml) (RSP-REQ-353). **Not executed manually**: the owner accepted equivalent evidence for this candidate ([decision](../reviews/m3-5-tst-332-verification-decision.md)); the procedure remains available.
The automated supporting check `test_332_guide_example` in `tests/m35` is
recorded in [the implementation record](m3-5-implementation.md) and does not
replace this procedure. The M3.4 steps of RSP-TST-332 remain covered by the
[M3.4 walkthrough](m3-4-tst-332-walkthrough.md) and its recorded execution.

Use a POSIX shell with Git, Python 3.11+ and a browser. `$CANDIDATE` is the
reviewed commit; `$W` is an empty scratch directory. Record the actual
observation for every step marked **Record**.

## 1. Install the candidate and export the guide

```bash
CANDIDATE=<commit under review>
W="$(cd "$(mktemp -d)" && pwd -P)"
git -C "$W" clone -q https://github.com/BenoitBouillard/reqspindle.git src
git -C "$W/src" checkout -q "$CANDIDATE"
python3 -m venv "$W/venv" && "$W/venv/bin/pip" install -q "$W/src"
"$W/venv/bin/reqspindle" docs --output-dir "$W/guides"
"$W/venv/bin/reqspindle" docs --output-dir "$W/guides" --check
```

Expected: every guide `current`. Read section "Project documents" of
`$W/guides/engineering-guide.md` in full. **Record:** candidate SHA and
`--check` output.

## 2. Standalone project-only documents (init layout)

```bash
git init -q "$W/demo"
"$W/venv/bin/reqspindle" init --project "$W/demo" --name Demo --namespace DEMO
mkdir "$W/demo/docs/design"
printf '# Engineering process\n\nprocessterm\n' > "$W/demo/docs/design/engineering-process.md"
printf '# System scope\n' > "$W/demo/docs/design/system-scope.md"
```

Edit `$W/demo/reqspindle.yaml` (the starter writes `config_version: '0.1'`) as the guide instructs: set
`config_version: "0.5"`, add `context: standalone` and a root `documents`
list with `docs/design/engineering-process.md` and
`docs/design/system-scope.md`. Do not add `documents` to any item. Commit and
validate:

```bash
git -C "$W/demo" add -A && git -C "$W/demo" -c user.name=T -c user.email=t@example.invalid commit -qm demo
"$W/venv/bin/reqspindle" validate --project "$W/demo" --format json > "$W/step2.json"; echo $?
```

Expected: exit 0, `report_version` `0.7`, no `DOCUMENT_` diagnostic.
**Record:** exit code and the two values.

## 3. Diagnostics and compatibility

1. Append `- docs/design/missing.md` and `- docs/design/system-scope.md#x`
   to the list, commit and validate: two `DOCUMENT_REFERENCE_INVALID`
   warnings (`missing`, `invalid`) with `artifact_id: null` and location
   `reqspindle.yaml`; exit 0. Remove them again.
2. Change `config_version` back to `"0.1"` and remove `context`: validation
   reports `CONFIG_INVALID`. Restore 0.5.
3. Repeat an entry: `CONFIG_INVALID`. Restore.

**Record:** codes, reasons and exit codes.

## 4. Portal consultation

```bash
"$W/venv/bin/reqspindle" build --project "$W/demo" --output-dir "$W/portal" --format json > "$W/build.json"
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$W/portal"
```

Open `http://127.0.0.1:8000/`. Expected: the overview shows "Project
documents" with links to both documents; Documents (list and tree) shows each
once; each page says "Project document" and "Selected as a project document
by reqspindle.yaml" and has no declaring item; the header search for
`processterm` finds the document. No item page mentions the documents.
**Record:** observations and `build_version` (`0.6`).

## 5. Federated source (documented equivalent)

Following the guide's federation paragraph, convert a copy of the demo into
a `federated-source` (configuration 0.5 with `documents`) and a second
checkout using configuration 0.4, and select both from a `federated-project`
integration directory. Expected: validation `report_version` `0.8`; the
overview groups project documents under the declaring source only; adding
`documents` to the integration configuration is `CONFIG_INVALID`.
**Record:** observations, or state that the step was not run.

## 6. Publication constraint

Modify `docs/design/system-scope.md` without committing and build with
`--allow-dirty`: `publication.reasons` contains `DOCUMENT_NOT_COMMITTED` and
the page says "Not established as committed". **Record:** the reasons list.
