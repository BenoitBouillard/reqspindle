# M3.3 implementation and verification candidate

## F-01 correction — BFCache restoration

The owner supplied the single blocking independent-review finding against
`1e8daea1f52f1ef0407d7fdfbbf814019cdb5085` and authorized this scoped correction.
This section records the implementer's response; targeted independent review and
owner acceptance remain pending. The correction and its evidence share one
commit with that candidate as parent. The original evidence below is preserved
at its original revision; approved engineering artifacts and the unrelated
TST-203/TST-206 failures are unchanged.

Affected requirements are RSP-REQ-339–343; the new lifecycle browser checks reuse
RSP-TST-320/321/323 and their existing typed requirement links. No test definition,
acceptance criterion or approval status was changed.

The local correction makes `pagehide` cleanup repeatable, resets visibility and
suspends diagram work while the document is hidden. A persisted `pageshow`
re-observes each block with its existing visibility observer. Visible diagrams
render afresh and previously unseen blocks remain lazy until scrolled into view.
Controls, the engine promise, sequential rendering and revision-based stale-result
checks are reused; the portal is not initialized again on restoration. The bundled
`portal.js` was regenerated with the unchanged dependency lock and toolchain.

### Verification and evidence reuse

[Correction evidence index](m3-3-evidence/bfcache-index.json),
[original-candidate reproduction](m3-3-evidence/bfcache-baseline.json),
[corrected lifecycle execution](m3-3-evidence/bfcache-corrected.json).
The index identifies the tested source files, generated bundle, installed wheel,
fixture commit, commands and output digests. Execution used the same local
macOS/Python/Chrome environment as the original implementation. Node/npm version
deviations remain as previously documented; no new dependency or platform was
introduced.

- **Actual Chrome BFCache reproduction:** the original candidate restored the
  same document after native navigation, with trusted `pagehide` and `pageshow`
  events carrying `persisted: true`. Its rendered diagram and exports were lost;
  the deferred block remained unrendered after scrolling. Chrome's BFCache was
  enabled by omitting Playwright's default `--disable-back-forward-cache` flag.
  The actual-navigation context used no request interception. The test waits for
  navigation commit and `pageshow`, since BFCache does not repeat `load`.
- **Actual corrected navigation:** three restores of the same document passed
  (back, forward, back). Rendering and both SVG/PNG export preparation recover on
  each return. Old download links are absent, owned Blob URLs are revoked and
  newly prepared exports have new URLs. The second block stays unrendered through
  all three returns and renders when scrolled into view after the third.
- **Simulated lifecycle checks, distinct from BFCache proof:** three explicitly
  dispatched hide/show cycles have `isTrusted: false`. Each cancels a held PNG
  decode, clears its image reference and URLs, blocks hidden theme-triggered work,
  resumes rendering and prevents stale downloads. A native render result held
  across hide/show is discarded by the existing revision check; only the fresh
  result enables export. These controlled events test otherwise difficult timing
  paths and are not reported as actual cache restoration.
- **Affected regressions:** all 49 existing Mermaid browser assertion groups
  passed against a portal built with the corrected installed wheel, including
  root/nested lazy loading, source fidelity, themes, failures, native limits,
  unsupported images, full SVG/PNG export and stale-export/resource protections.
  The targeted raw-source Node test passed; TypeScript checking and asset build
  passed; `tests/m3/test_mermaid.py` returned three passes. Installed static
  resources match source/wheel bytes and the generated publication-gate inventory
  was verified. The reusable two-block fixture script produces the same tracked
  source bytes as the exercised fixture.
- **Engineering collection:** validation still exits 0 with 38 files, 613
  artifacts, valid integrity, compliant policies, complete evaluation/diagnostics
  and zero diagnostic identities.

The correction changes only diagram lifecycle handling and its application bundle.
Python behavior, Markdown generation, CSP, dependencies/notices, schemas, guides
and engineering artifacts are unchanged. The original full Python regression,
non-diagram portal/federation/traceability evidence, dependency review and
packaging/determinism evidence remain applicable; they were not repeated. The
original two baseline-reproduced M3.2 failures and platform exclusions remain
open as recorded below. No remaining failure was observed in the affected
correction checks. No merge, release or publication was performed.

## Original implementation evidence — 1e8daea

Date: 2026-12-15. Branch: `work-m3.3`. This record accompanies the single
implementation commit whose parent is authorized starting revision
`d9d319e48d9fe3600c590c3a95f3331df9d2907e`. The tested source/asset hashes and wheel
identity are recorded in [the generated evidence index](m3-3-evidence/index.json).
Evidence was collected against the implementation working tree before committing;
its production files are identified by those hashes, rather than a future commit
hash. No release version change was made (installed development tool: 0.5.0).

The [human specification/plan approval](../reviews/m3-3-final-specification-plan-approval.md)
and [implementation authorization](../reviews/m3-3-implementation-authorization.md)
are separate gates. The owner additionally authorized this implementation from the
starting revision above in the task instruction. Implementation and verification
are recorded here; independent review and owner acceptance remain pending. No
approved requirements, acceptance definitions, lifecycle states or decisions were
changed. No merge, release, push or publication was performed.

## Implementation scope

All six approved work packages are implemented using the existing mechanisms:

1. Mermaid 12.4.1 is pinned in the production lock and bundled by the existing
   esbuild toolchain into a separate lazy asset. Actual bundled packages generate
   their license notices. The content-addressed asset, notices, generation proof,
   inventory and wheel package data use the existing paths. `type-fest` 4.41.0 is a
   build-only dependency needed by Mermaid's published TypeScript declarations.
2. The closed Markdown renderer recognizes standard `mermaid` fences and emits
   escaped inert source. The existing artifact-body path covers all ten kinds,
   YAML and Markdown records, and federated sources. Other fences, Markdown,
   resource admission and engineering relationships are preserved. Neither build
   nor validate executes Mermaid or validates its syntax.
3. IntersectionObserver triggers lazy loading; a promise chain renders visible
   blocks sequentially. Native strict configuration protects security, limits,
   text labels and application theme. The raw guard counts 50,000 UTF-16 code
   units including comments. Rejected promises, native error elements and the
   pinned engine's resolved text-limit replacement are failed local states.
   The replacement's message can be split across SVG text elements; its node
   text is checked without whitespace. A simple image/feImage/img output check
   rejects detected image-bearing diagrams and their exports.
4. CSP uses exactly the approved style-element/style-attribute allowances and
   `img-src 'self' blob:`. Other directives are unchanged. No additional policy
   relaxation, sanitizer, parser or rendering isolation was introduced.
5. Shared controls provide source/copy, responsive display, a full-screen dialog,
   pointer and keyboard pan/zoom, theme rerendering and full-viewBox SVG/PNG
   downloads. Invalidation clears old success and download state. Application
   Blob URLs and temporary image/canvas references are released on replacement,
   failure, theme invalidation and pagehide, including pending PNG decoding.
   Native Journey and Timeline `textPlacement: tspan` settings are protected:
   their default HTML-label mode prevented Journey PNG conversion in Chrome.
   This uses the engine's own text renderer and preserves the approved design.
6. The installed Engineering Guide documents the pin, primary families,
   experimental syntax, examples, restrictions, failures, exports and accepted
   residual limitations. Tests and evidence reference the existing approved IDs.

## Executed verification

One environment: local macOS 27.2 arm64, existing virtual environment Python
3.11.7, Git 2.54.0, Google Chrome 159.0.8154.59 via pinned Playwright 1.58.2,
esbuild 0.27.3. Actual Node 26.15.0/npm 11.21.3 differ from the documented Node
24.22.3/npm 11.19.1. No unrelated toolchain upgrade or second platform campaign
was performed. Sandbox-denied initial loopback/npm attempts were rerun with the
required access; these are environment failures, not passing product evidence.

| Definitions / review points | Actual evidence |
| --- | --- |
| RSP-TST-319, REQ-338/340 | `tests/m3/test_mermaid.py` and the installed Chrome campaign cover all ten artifact kinds, YAML/Markdown records, ordinary code/Markdown, repeated diagrams and documentary ID labels. The federated Chrome smoke renders distinct first/second source bodies. Source repositories remain unchanged by builds. |
| RSP-TST-320, REQ-339, NB-02 | Final wheel static resources and guide match source and installed package bytes. Inventory and explicit publication-gate proof verified. Two builds of the committed diagram fixture have 88 identical paths/bytes. A build with `PATH=/usr/bin:/bin` (no Node) has the same output. Root/nested local HTTP work without external retrieval; homepage/off-screen blocks do not load Mermaid until needed. |
| RSP-TST-321, REQ-340/341 | Documented representative families render and convert to PNG. Light/dark full SVG and PNG downloads open independently with no automatic resource dependencies. Source copy, full-screen return, narrow/wide display, pointer/keyboard pan and zoom pass. A tall diagram's PNG height equals its full viewBox height despite viewport clipping and zoom. Light/dark representative PNGs were also visually inspected. |
| RSP-TST-322, REQ-342, NB-01/05 | Malformed syntax builds with the publication gate and validates; local browser failure preserves copyable source, disables both exports and leaves other diagrams/content usable. Multiple diagrams recover after a failure. |
| RSP-TST-323, REQ-343, NB-03 | Raw exact/over boundaries, comment-heavy source, UTF-16 semantics and pre-engine rejection pass. Native edge limits, protected overrides, HTML/script/CSS attempts, active links, local PNG/SVG and off-origin image attempts are exercised. Same-origin retrieval is observed and output discarded; CSP blocks off-origin retrieval before an HTTP request reaches the route interceptor. Ordinary raster/SVG rejection regressions remain in the Python and portal browser suites (TST-057/137/138). |
| Final review: stale results and lifetimes | Actual pinned native text-limit replacement is injected into the application return path after success: prior SVG/downloads are invalidated, source/error remain and both exports stay disabled. Injected decode failure, pending decode during theme update and pagehide checks release owned URLs/references and prevent stale downloads. This is controlled fault injection of the same application path, not a second renderer. |
| RSP-TST-324, REQ-344, NB-06 | Installed guide export/check and source/wheel byte equality pass; the browser renders both exact exported guide examples. Guide review confirms image restrictions, same-origin paths outside the portal, no isolation, user-activated HTTPS links and absence of time/memory guarantees. |
| NB-04: dependencies | Bundle metafile and generated notices identify actual packages, including Mermaid 12.4.1, DOMPurify 3.5.1 and elkjs 0.12.2. DOMPurify uses Apache-2.0; ELK uses EPL-2.0 with license text and source-availability notice. The elkjs 0.12.2 source tag was verified. All 14 published Mermaid advisories were reviewed against the pin. npm audit reports only the existing low esbuild Windows development-server advisory (GHSA-g7r4-m6w7-qqqr); that server/platform path is unused. The toolchain pin is retained. |

Commands and machine outputs are retained in [the evidence directory](m3-3-evidence/).
Frontend `typecheck`, `build` and all 14 Node tests passed. The full applicable
installed-wheel selection `pytest -q -rs tests/m2 tests/m3 tests/m32 tests/m4
tests/m5` returned **1,309 passed, two failed, four skipped**. This includes the
inherited integration assertions imported by the adopted suites. Final affected
portal/federation verification returned **110 passed**. The installed guide,
onboarding, authoring, Markdown/federation and inherited compatibility selection
returned **123 passed, one Windows-only skip**. New M3.3 tests use existing
TST-319/320/322/323 definitions and preserve their typed requirement links; no
engineering test definition was retired or reapproved.

Existing portal/explorer, clipped diagnostic and paginated catalogue Chrome
smokes passed at root and nested paths with no external requests. The inherited
traceability smoke passed five exact JSON/CSV scopes, four invalid scopes, three
repeated closes and both interrupted-load paths. The federated/local/diagnostic
Chrome regression and CLI JSON parity passed, with added federated diagram checks.
Later changes affect only diagram code and its packaged bytes; the passing
unrelated Python/browser regression evidence remains applicable. The final
installed portal suite, M3.3 browser campaign and package/inventory checks cover
the changed paths. The full suite was not repeated solely to refresh its revision.

## Remaining failures and limitations

Two unchanged M3.2 cases fail identically with the authorized starting revision's
Python source and the candidate on this case-insensitive macOS filesystem:

- `tests/m32/test_empty.py::test_discovery_successor` (TST-203): expected clean,
  observed dirty after the case-only rename fixture.
- `tests/m32/test_next_id.py::test_206_git_independence_and_nested_marker`
  (TST-206): expected `DEMO-REQ-010`, observed `DEMO-REQ-001` for the explicit
  filename selection after differently cased filename creation.

Their baseline reproductions are retained. They were not changed or waived to
make M3.3 pass. Three full-suite skips are native Windows cases outside the
approved current platform scope. The fourth was initially the absent installed
v0.3.1 reference interpreter; using the existing reference wheel locally made that
compatibility test pass (one pass). The historical standalone M1 report/parsing
suite is outside the adopted regression contract; no native Linux/Windows or
additional browser execution is claimed.

Final engineering validation exits 0: 38 files, 613 artifacts, valid integrity,
compliant policies, complete evaluation/diagnostics and zero diagnostic identities.
The starting revision source and candidate diagnostic sets are both empty;
no findings were suppressed. Definition coverage is not execution approval or
mitigation effectiveness. The accepted native-renderer residual risks and
historical feasibility F-01/F-02 FAIL records remain unchanged. Independent review,
owner acceptance and any decision on the existing M3.2 failures remain outstanding.

Staged whitespace checking flags only verbatim captured pytest logs and upstream
Mermaid bundle/license whitespace. These generated bytes are retained unchanged;
authored implementation paths have no whitespace diagnostics.
