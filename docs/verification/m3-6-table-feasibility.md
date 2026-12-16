# M3.6 — Markdown table sizing feasibility (D09)

Status: pre-implementation experiments. This is design evidence, not verification of an implementation.

Environment: macOS, local Chrome through Playwright; `ca4dc19`, installed ReqSpindle 0.5.3. Tables were produced by the portal's own `render_markdown` and styled with the current `status.css` plus one override per variant. Fixtures and scripts were temporary and are not in the repository.

## Method

Five tables: identifiers with long prose; check marks, numbers and statuses; 14 narrow columns; long URL and hash; dates, inline code, paths and prose. Four host widths: 358, 616, 992, 1630 px, giving 20 cases per variant. "Split" counts words of at most 24 characters rendered on more than one line.

## Results

| Variant | Split words | Cases scrolling | Check-mark column at 616 | 14 columns at 616 |
| --- | --- | --- | --- | --- |
| Current | 137 | 1 | 35 px | fits, headers split |
| Scoped wrapping only | 22 | 7 | 35 px | 654 px |
| + `word-break: keep-all` | 22 | 7 | 35 px | 654 px |
| + `hyphens: none` | 22 | 7 | 35 px | 654 px |
| + `line-break: strict` | 22 | 7 | 35 px | 654 px |
| + 8ch cell floor | 14 | 10 | 109 px | 1533 px |
| + `max-content` table, capped cells | 0 | 12 | 35 px | 654 px |
| + unbreakable short words (renderer) | 0 | 7 | 35 px | 654 px |
| **+ and breakable very long words (renderer)** | **0** | **4** | **35 px** | **654 px** |

"Scoped wrapping" is `main { overflow-wrap: break-word }` with `overflow-wrap: normal` in table cells.

## Recommendation

1. Replace the inherited `overflow-wrap: anywhere` on `main` with `break-word`; use normal wrapping in cells.
2. In Markdown table cells, the renderer wraps in a `span`:
   - a word of at most 24 characters containing a hyphen, dash, slash or question mark: `white-space: nowrap`;
   - a word longer than 24 characters: `overflow-wrap: anywhere`.
3. In generated tables, apply no-wrap to existing identifier elements, and give the graph edge table the same identifier class.

The text content is unchanged, so copying and search are unaffected. No JavaScript sizing, column rule, identifier pattern, minimum width or maximum width is involved. The 24-character threshold is a delegated detail.

The four scrolling cases are those where the unbreakable content cannot fit the host width.

## Check on real pages

44 pages of the ApiScale and ReqSpindle portals at 1280 and 390, with the renderer rule emulated in the page:

| Measure | 1280 | 390 |
| --- | --- | --- |
| Split words in cells and headings, current | 316 | 1890 |
| Split words, proposed | 6 | 9 |
| Pages with horizontal page overflow | 0 | 0 |
| Page script errors | 0 | 0 |

The remaining splits are ordinary hyphenated compounds in prose.

## Limitations

- Where a long prose column shares a narrow screen with several identifier columns, it becomes narrow and rows grow (907 to 1418 px in one case at 358 px).
- A word split across inline formatting (for example partly bold) is not protected.
- A hyphenated word longer than the threshold may break.
- Chrome only. The renderer change itself is not implemented or tested.

## Related observation: diagrams and width

Removing the aside (CSS emulation) on ApiScale pages at 1280 raised the mean Mermaid display scale from 0.79 to 0.98. Diagrams render lazily, so only 6 of 20 were measured. The existing 65vh height limit is unaffected.
