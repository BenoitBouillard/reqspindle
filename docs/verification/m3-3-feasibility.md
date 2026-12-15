# M3.3 targeted technical feasibility evidence

Date: 2026-12-15. Tested repository: `BenoitBouillard/reqspindle`, branch `work-m3.3`, clean baseline `d0b1a067e0b81e37d87857513f407486d5772349`. This is an authored investigation record, not a generated validation report, artifact approval, acceptance execution or implementation authorization.

**F-01: FAIL against the complete retained security boundary.** CSP compatibility itself is established: native rendering requires inline style elements and attributes; Blob-based rasterization additionally requires `img-src blob:`. Scripts remain restricted to local assets and cross-origin automatic retrieval remains blocked. However, strict Mermaid also fetches author-specified same-origin SVG images, violating the retained prohibition on arbitrary SVG references. The tested native configuration does not prevent this.

**F-02: FAIL.** Reference-free diagrams export successfully, but generated SVG retains relative image dependencies. Independently opening that SVG fetches the referenced file; moving the SVG without it cannot preserve the image. PNG conversion succeeds but omits the referenced image. Native strict mode and the tested native DOMPurify configuration do not resolve this incompatibility.

Do not proceed to implementation on the strength of this investigation. Present these concrete conflicts to the owner; do not silently relax the requirements or add image filtering, inlining, a sanitizer, a parser, a sandbox or another security mechanism.

## Authority, affected obligations and baseline validation

Read `AGENTS.md`, README engineering-baseline links, the AI and verification execution policies, engineering conventions, the architecture overview, M3 portal contract, ADR-003 (draft/proposed) and ADR-009 (approved/accepted), the M3.3 functional decisions, requirements and acceptance cases, [technical design](../architecture/m3-3-mermaid.md), and [security amendment approval](../reviews/m3-3-security-amendment-approval.md).

The local clean branch initially pointed to `4b8954b5e4f3ad71bac733a8b7919d482b12f392`. `git fetch origin work-m3.3` followed by `git merge --ff-only origin/work-m3.3` established the requested baseline. Inspection of `git diff 4b8954b d0b1a06` confirmed the authorized REQ-343 description and TST-323 steps/expected replacement, unchanged IDs/statuses/typed links, decisions 14/15 and the approval record. The rejected-diagram export check is retained. The amendment approval authorizes these technical investigations and planning, explicitly withholding implementation authorization. No artifact status or approved engineering text was changed by this investigation.

Affected IDs identified before experimentation:

| Investigation | Requirements | Existing acceptance definitions informing the probe |
| --- | --- | --- |
| F-01, native settings and resource behavior | RSP-REQ-088, 170, 338, 339, 342, 343 | RSP-TST-319, 320, 322, 323 |
| F-02, images and independent exports | RSP-REQ-088, 341, 343 | RSP-TST-321, 323 |
| Version, notices and limitations | RSP-REQ-339, 344 | RSP-TST-320, 324 |

RSP-TST-057/137/138 raster-only regression obligations remain applicable; they were not retired, modified or executed here. This probe does not constitute execution of the complete acceptance cases and creates no test definitions or execution artifacts. NB-01–06 remain implementation/acceptance obligations where not resolved below.

Executed once at the clean amended baseline:

```sh
PYTHONPATH="$PWD/build/local-source" .venv/bin/python -m reqspindle validate \
  --project . --format json > /tmp/m33-baseline-validation.json
```

Exit 0; tool 0.5.0; 38 files, 613 artifacts; zero errors, warnings, infos or waived findings; `integrity=valid`, `policy_compliance=compliant`, `evaluation_complete=true`, `diagnostics_complete=true`, `diagnostics=[]`; source commit exactly `d0b1a06`, workspace clean. The owner-reported preceding revision also had an empty diagnostic identity set; there are no introduced or outstanding diagnostic identities to disposition. Reviewed links/lifecycle preserve the approved amendment's scope. Definition coverage is not execution evidence or mitigation effectiveness.

## One environment and disposable method

Local macOS 27.2 arm64, existing `.venv` Python 3.11.7, installed Google Chrome **159.0.8154.59**, headless through the existing frontend Playwright **1.58.2**. Node **26.15.0**, npm **11.21.3**, esbuild **0.27.3**. The local development guide specifies Node 24.22.3/npm 11.19.1; the available executables were newer. This is an explicit tool-version deviation, not an assertion that the specified versions were executed. The existing frontend toolchain and its pinned esbuild/Playwright were used; no second environment or CI campaign was used. Mermaid's declared Node minimum is 22.12.0, satisfied by the available Node.

The repository package manifest and lock were copied to `/tmp/reqspindle-m33`; installation and experiment scripts stayed there. No application code, repository dependency, bundle or lockfile was changed. Registry access, Chrome and loopback listening required sandbox escalation; initial sandboxed npm DNS and loopback-listening attempts failed, then succeeded with escalation. These operational failures are not Mermaid failures.

Actual dependency/build/run commands (temporary scripts removed after recording results):

```sh
mkdir -p /tmp/reqspindle-m33
cp frontend/package.json frontend/package-lock.json /tmp/reqspindle-m33/
npm view mermaid version dist.integrity --json --fetch-retries=0 \
  --fetch-timeout=15000 --cache /tmp/m33-npm-cache
npm --prefix /tmp/reqspindle-m33 install --ignore-scripts --save-exact \
  mermaid@12.4.1 --cache /tmp/m33-npm-cache --fetch-retries=0 --fetch-timeout=20000
npm --prefix /tmp/reqspindle-m33 audit --json --cache /tmp/m33-npm-cache
curl -fsSL 'https://api.github.com/repos/mermaid-js/mermaid/security-advisories?per_page=100'
node /tmp/reqspindle-m33/build.mjs
node /tmp/reqspindle-m33/probe.mjs
node /tmp/reqspindle-m33/focus.mjs
node /tmp/reqspindle-m33/references.mjs
```

The build script used esbuild `bundle:true`, `platform:'browser'`, `target:'es2022'`, `format:'esm'`, `legalComments:'inline'`, `metafile:true`, with an entry importing `mermaid` and exposing it to the probe. The loopback server delivered this local bundle and a minimal HTML document with the actual portal meta CSP copied from `src/reqspindle/portal/templates/status.html`. A sentinel paragraph and a diagram container represented unrelated page content. Playwright recorded requests and CSP violation events. Cross-origin HTTP requests were intercepted and aborted if they escaped CSP, preventing contact with the test destinations; none reached that interceptor. A CSP-blocked request event is distinguished from an actual network retrieval.

The first probe established CSP and reference behavior. Focused corrections then served an actually valid local PNG (the initial missing fixture gave only a decoding error), set explicit export dimensions, and tested meaningful non-comment text at the input boundary. The last two small follow-ups tested upstream CSS cases, narrower CSP directives, native `FORBID_TAGS`, and a red image plus an SVG reference. They addressed concrete uncertainties, not a second product implementation. Experiments rendered sequentially in the ordinary document, without iframe, separate rendering context, custom sanitization or Mermaid syntax parsing.

## Selected release, advisories and licenses

Select **Mermaid 12.4.1** for this feasibility result, a current stable maintained upstream release dated 2026-12-01, rather than a prerelease or an older affected version. [Upstream release](https://github.com/mermaid-js/mermaid/releases/tag/mermaid%4012.4.1), [configuration documentation](https://mermaid.js.org/config/schema-docs/config.html), [security guidance](https://github.com/mermaid-js/mermaid/blob/develop/packages/mermaid/src/docs/community/security.md).

Registry tarball integrity: `sha512-8uCLCSeow+N6CrNzAB54lbNFipC1DOPXZeOTeSlfvJaNUohg0A9eebmJNxs4Ik/OyEDqmF2thvyCzkwkmNnTtg==`. Disposable lock SHA-256: `72a85f86aac227281314bbd1b88e83c109ebb8f263b10edd31ad3c7ab0283f14`. These identify what was tested; no production dependency pin was applied.

Reviewed all 14 published entries returned by the [upstream advisory API](https://api.github.com/repos/mermaid-js/mermaid/security-advisories?per_page=100), checking their affected/patched ranges and the applicable CSS advisory descriptions:

| GHSA (link to upstream) | Issue | Recorded patched version in the relevant lineage |
| --- | --- | --- |
| [3rrr-jr9j-h3q3](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-3rrr-jr9j-h3q3) | Architecture prototype pollution | 11.16.1 |
| [rhh3-jpg6-66xh](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-rhh3-jpg6-66xh) | Radar DoS | 11.16.1 |
| [2v8p-3f2j-5mp7](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-2v8p-3f2j-5mp7) | XY chart infinite loop | 11.16.1 / 10.9.8 |
| [c4c3-pg64-4m4v](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-c4c3-pg64-4m4v) | Configuration prototype pollution | 11.16.1 / 10.9.8 |
| [6x64-9x62-f2gx](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-6x64-9x62-f2gx) | CSS escaping through sibling selectors | 11.16.1 / 10.9.8 |
| [87f9-hvmw-gh4p](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-87f9-hvmw-gh4p) | Configuration CSS injection | 11.15.0 / 10.9.6 |
| [ghcm-xqfw-q4vr](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-ghcm-xqfw-q4vr) | State classDef HTML injection | 11.15.0 / 10.9.6 |
| [6m6c-36f7-fhxh](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-6m6c-36f7-fhxh) | Gantt infinite loop | 11.15.0 / 10.9.6 |
| [xcj9-5m2h-648r](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-xcj9-5m2h-648r) | classDef CSS injection | 11.15.0 / 10.9.6 |
| [8gwm-58g9-j8pw](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-8gwm-58g9-j8pw) | Architecture iconText XSS | 11.10.0 |
| [7rqq-prvp-x9jh](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-7rqq-prvp-x9jh) | Sequence label XSS | 11.10.0 / 10.9.4 |
| [m4gq-x24j-jpmf](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-m4gq-x24j-jpmf) | Bundled DOMPurify prototype pollution | 10.9.3 / 11.0.0 |
| [x3vm-38hw-55wf](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-x3vm-38hw-55wf) | Historical CSS injection | 9.1.2; advisory's historical affected range is broadly written as `8+` |
| [p3rp-vmj9-gv6v](https://github.com/mermaid-js/mermaid/security/advisories/GHSA-p3rp-vmj9-gv6v) | Historical sanitization XSS | API lists 8.13.6 as affected, no patched version field |

The explicit modern affected ranges exclude 12.4.1; historical advisory wording is not an unlimited guarantee. The release is beyond the recorded fixes. npm audit exited 1 solely for one low finding in existing dev-tool esbuild 0.27.3: [GHSA-g7r4-m6w7-qqqr](https://github.com/advisories/GHSA-g7r4-m6w7-qqqr), Windows development-server file reading, fixed in 0.28.1. This experiment ran macOS, used esbuild only to bundle and used Node's HTTP server. No fix or unrelated toolchain update was applied. No Mermaid/runtime dependency advisory was returned for the tested resolution. Recheck advisories and regenerate a reviewed lock before any implementation/distribution; absence of an advisory is not a security guarantee.

License review inspected bundled package metadata using esbuild's input inventory (60 package identities), Mermaid's MIT license, Khroma's actual `license` file (MIT despite missing metadata), and ELK's `LICENSE.md` (EPL-2.0). Most dependencies are MIT/ISC/BSD-3-Clause; Chevrotain packages are Apache-2.0; DOMPurify 3.5.1 offers MPL-2.0 OR Apache-2.0 (recommend the Apache option). ELK 0.12.2 declares EPL-2.0 OR GPL-3.0-or-later: use the EPL option and retain its notices plus the applicable source-availability information when distributing it. Do not treat all dependencies as MIT or discard their notice/source obligations. No license approval or production notice packaging is asserted here. No optional remote icons, fonts or external renderers were registered.

Important resolved runtime identities: Mermaid 12.4.1; DOMPurify 3.5.1; `@braintree/sanitize-url` 7.1.2; `@mermaid-js/parser` 2.0.1; Chevrotain 13.2.0; Cytoscape 3.35.1 (distinct from the portal's existing 3.33.1 pin); ELK 0.12.2; KaTeX 0.18.10; marked 16.4.2; stylis 4.4.0; Khroma 2.1.0. A future production bundle must inventory its actual transitive versions/licenses, retain license texts and copyright notices, and verify wheel/inventory inclusion under NB-02/04. The disposable lock is intentionally not retained.

## Native settings and resource limitations

The exact application-owned configuration used for the main probe was:

```js
{
  startOnLoad: false,
  securityLevel: 'strict',
  maxTextSize: 50000,
  maxEdges: 500,
  htmlLabels: false,
  flowchart: { htmlLabels: false },
  fontFamily: 'Arial, sans-serif',
  suppressErrorRendering: true,
  arrowMarkerAbsolute: false,
  secure: [
    'secure', 'securityLevel', 'startOnLoad', 'maxTextSize', 'maxEdges',
    'suppressErrorRendering', 'htmlLabels', 'flowchart', 'dompurifyConfig',
    'themeCSS', 'themeVariables', 'fontFamily', 'altFontFamily',
    'arrowMarkerAbsolute'
  ]
}
```

Mermaid merges its default protected settings into `secure`; observed settings remained strict/false/50000/500 after authored overrides. Protecting the complete `flowchart` object prevents the diagram-specific HTML-label override. Disabling HTML labels avoids foreignObject-based rasterization for the tested diagrams. Keep these native settings as the candidate configuration, conditional on resolving the failures; they are not sufficient security approval. Leave native sanitization enabled. Do not expose configuration setters to authored objects, register remote resources or call returned callback bindings from this probe.

Follow-ups additionally initialized native `dompurifyConfig: {FORBID_TAGS: ['image', 'img', 'foreignObject']}`. It **did not strip generated `<image href="/authored.png">` or `<image href="/authored.svg">`**. Inspection explains the limit: the configurable sanitization is used for text; the final SVG sanitization in `renderDiagram` uses its own native configuration. No direct DOMPurify call or custom hook was added.

Recommend 50,000 native text units and 500 native edges as provisional fixed limits, with ordinary lazy, sequential rendering. They are upstream-scale defaults, not measured safe workload guarantees. Observed boundaries:

| Input | Actual result |
| --- | --- |
| `flowchart LR` with a quoted label making total source exactly 50,000 ASCII characters | Rendered; exported canvas 168 × 45,332; approximately 8.45 s including rendering and rasterization |
| Same pattern, 50,001 characters | **Resolved successfully with a replacement “Maximum text size in diagram exceeded” SVG**, not a rejected promise; the probe could export that replacement |
| 50,000 / 50,001 characters mostly in a `%%` comment | Both rendered the short diagram; preprocessing strips comments before the render-length check |
| 500 repeated `A-->B` edges | Rendered; approximately 1.83 s including export, 7,600 × 56 canvas |
| 501 repeated edges | Rejected: “Edge limit exceeded. 500 edges found, but the limit is 500.” No export produced |

Native input size is not a raw-source memory limit, edge enforcement is diagram-specific rather than a universal complexity bound, and neither provides a timeout, dimension/memory cap or isolation. The oversize substitution is a separate integration gap for REQ-342/TST-323 and NB-05: treating every resolved render as exportable would export a limit error. This was observed, not fixed or waived. A production local-error/export-state solution has not been established by this investigation. No custom complexity analysis or scheduler was introduced.

## F-01: CSP experiment and boundary conflict

Original portal policy:

```text
default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'self'; object-src 'none'
```

Rendered `flowchart LR; A[Requirements] --> B[Tests]` with an external local bundle, native strict configuration and no iframe. Observations:

| Policy variation | Result |
| --- | --- |
| Original | Mermaid returned SVG, but native inline style elements/attributes were blocked. Node fill computed black; diagram not correctly styled. Blob SVG image load blocked |
| Permit inline style elements only, attributes `none` | Stylesheet applied (white node fill); inline-attribute violations remained |
| Permit inline attributes only, style elements restricted to self | Stylesheet blocked; black fill remained |
| Permit both inline style elements and attributes | Styled rendering, no style violations; Blob load still blocked |
| Both style allowances plus `img-src 'self' blob:` | Styled rendering and Blob image decoding succeeded; no violations for the reference-free flowchart |

The narrow directive separation tested for display was:

```text
style-src 'self'; style-src-elem 'self' 'unsafe-inline'; style-src-attr 'unsafe-inline'
```

The equivalent shorter `style-src 'self' 'unsafe-inline'` also worked. For the tested raster path add only `blob:` to `img-src`; `data:`, script `unsafe-inline`, `unsafe-eval`, remote hosts, object or frame permissions were unnecessary. Keep all other original directives. Font assets were unnecessary for these Arial/text-label examples. These allowances are document-wide and require an explicit reviewed integration change; this evidence applies no CSP change to the portal. Dynamic hashes/nonces or CSS rewriting were not introduced or tested.

HTML/script label attempts produced inert text, no script/image/foreignObject element and no execution. A `javascript:` click URL lost its href; a callback was not enabled. HTTPS navigation links **remain real links even in strict mode**, as inspected in inline and standalone SVG: strict must not be documented as disabling every link. No automatic request occurred for those links; user navigation was not exercised. Frontmatter `themeCSS` sibling-selector injection and the advisory fontFamily injection were protected; the state `classDef` breakout example rendered with the sentinel still displayed and without retrieving the external image; its output did not retain the external URL or `background-image` declaration. A flowchart CSS `url(...)` attempt was rejected by the parser, including an escaped-parentheses variant; that rejection alone does not establish a general CSS guarantee. Other valid diagrams continued rendering after failures, and the sentinel remained visible and script execution marker false.

External image case:

```mermaid
flowchart LR
 A@{ img: "https://example.invalid/diagram.png", label: "External", w: 60, h: 60, constraint: "on" } --> B[Tests]
```

Native rendering attempted image decoding; CSP reported `img-src` blocking that URL and rendering rejected with `EncodingError`. No cross-origin HTTP request escaped CSP, and no export was produced.

**Concrete retained-boundary failure:** the same syntax using `img: "/authored.svg"` rendered successfully, fetched the same-origin SVG, and returned `<image href="/authored.svg">`, with no CSP violation. The server provided a harmless 16 × 16 red SVG rectangle. This succeeded even with native `FORBID_TAGS` configured above. Same-origin PNG references also render, outside the existing Python raster admission path. `img-src 'self'` distinguishes origins, not approved raster assets from arbitrary SVG references. REQ-088 explicitly retains that prohibition; NB-03 does not authorize bypassing it through an authored diagram URL. No executable payload or exploit is needed to demonstrate this incompatibility.

**F-01 conclusion: FAIL.** Minimal browser compatibility adjustments are known, and cross-origin retrieval/script restrictions survived the exercised cases, but those settings and native strict mode do not preserve the complete existing image-reference boundary. Do not resolve this by broadening permissions or silently reclassifying authored references as trusted renderer assets. Owner disposition is needed before implementation authorization.

## F-02: standalone SVG and PNG exports

For successfully returned SVG, the experiment inserted native output into its sole-child diagram container. It used the SVG DOM `viewBox.baseVal` to set explicit numeric `width`/`height`, then `XMLSerializer.serializeToString(svgElement)`. This is ordinary browser serialization and dimension handling, not a custom parser or sanitizer. Initial raw responsive SVG gave default image dimensions (for example 300 × 47); explicit dimensions preserved the intended flowchart bounds (360 × 56).

SVG export used a Blob of `image/svg+xml`. PNG used `URL.createObjectURL(svgBlob)`, `Image.onload`, a canvas sized from `naturalWidth/Height`, `drawImage`, and `canvas.toBlob(..., 'image/png')`. Blob URLs were revoked after use, including failed decoding. Independent top-level browser documents served exported SVG/PNG with the proper MIME type and **no portal HTML, JavaScript or CSP**. Request observation continued. Images were not rewritten or given a protective export CSP.

| Case | Inline/native result and standalone export result |
| --- | --- |
| Flowchart `Requirements --> Tests` | SVG and PNG opened; PNG 360 × 56 / 3,566 bytes; no resource retrieval or active content observed; PNG visually inspected |
| Sequence `Alice->>Bob: Hello; Bob-->>Alice: Verified` | SVG and PNG opened; PNG 450 × 305 / 12,786 bytes; no resource retrieval or active content observed |
| HTML/script labels, unsafe URL/callback, protected configuration overrides | Returned SVGs/PNGs opened; no script marker, unauthorized external automatic retrieval or generated foreignObject observed |
| Upstream state/configuration CSS cases | Supported tested cases opened independently without automatic external retrieval; rejected flowchart CSS had no export |
| Cross-origin image reference | Rendering rejected due to CSP/decode failure; no export file existed. Attempted standalone access to absent output failed rather than exposing rejected input |
| Local PNG reference | SVG retained `/authored.png`; standalone SVG fetched that file again. PNG succeeded but did not contain the referenced image |
| Local SVG reference | SVG retained `/authored.svg`; standalone SVG fetched that file again. PNG succeeded but omitted the referenced SVG image |
| Invalid Mermaid and 501 edges | Render promises rejected; experiment produced no export |
| Native text-size replacement | Render promise resolved and replacement SVG/PNG could be exported: negative export gate still needs resolution |

The decisive valid-raster fixture was a locally generated 16 × 16 solid red PNG. Source:

```mermaid
flowchart LR
 A@{ img: "/authored.png", label: "Red image", w: 60, h: 60, constraint: "on" } --> B[Tests]
```

Standalone SVG showed the red rectangle, label and Tests node and fetched `/authored.png`. Blob-to-canvas PNG (280 × 104 / 4,262 bytes) showed the label, connecting diagram and Tests node but **a blank image area instead of the red rectangle**. Both outputs were visually inspected in the tool. There was no canvas taint exception; successful `toBlob` did not imply faithful export. The equivalent local SVG reference yielded PNG 305 × 104 / 4,902 bytes with the same missing-image problem. Independent PNGs make no resource requests, but that does not make an incomplete raster faithful.

**F-02 conclusion: FAIL.** Standard APIs suffice for representative reference-free SVG/PNG exports. They do not make a reference-bearing native SVG independent, remove its dependencies, or make browser image-mode rasterization reproduce them. Native `dompurifyConfig` did not eliminate the generated reference. External-reference rejection and rejected-promise suppression worked in the probe, but are not enough to satisfy REQ-341/343 and TST-323 across these cases.

## Limits and next decision

These are representative feasibility checks, not a security certification or complete M3.3 acceptance. Not run: full supported-diagram family coverage, all Markdown surfaces, wheel/inventory/notices packaging, deterministic portal generation, root/nested product deployments, lazy visibility integration, themes, full-screen/zoom/pan/accessibility controls, full regression suite, alternate browser/OS/runtime campaigns, manual link activation, or arbitrary DoS qualification. Sequential probe renders demonstrate recovery after reported failures, not a production lazy-rendering implementation. No claim is made that an untested alternative configuration is impossible.

The owner should review the same-origin SVG admission conflict, reference-dependent/faulty exports, and native text-limit success substitution before authorizing implementation. Keep the approved artifacts unchanged until a scoped owner decision establishes a feasible contract/approach. No additional mechanism or scope amendment is proposed or implemented here. Temporary code, installed experiment dependencies and exports were removed; only this evidence document is committed.
