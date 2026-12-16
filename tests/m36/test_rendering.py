"""M3.6 rendering oracles: Markdown table words (RSP-TST-137) and document titles (RSP-TST-327)."""

import re

from reqspindle.portal.render import Media, render_markdown


def render(text, **options):
    return str(render_markdown(text, resolve_link=lambda value: value if value.endswith(".html") else None,
                               resolve_image=lambda value: Media(), **options))


def text_of(html):
    return re.sub(r"<[^>]+>", "", html)


TABLE = """| ID | Done | Count | Status | Description |
| --- | :-: | --: | --- | --- |
| DEC-001 | ✓ | 3 | approved | Short identifiers such as APS-UC-026 and RSP-REQ-354 stay whole in prose. |
| [RSP-REQ-354](page.html) | ✗ | 12 | in_review | Long https://example.com/a/very/long/path/that/never/ends?with=query&and=more value. |
| `RSP-TST-137` | ✓ | 0 | draft | Inline `a-very-long-inline-code-token-value` and **bold** or *em* text; escaped a\\-b. |
"""


# RSP-REQ-170 / RSP-TST-137: short identifiers whole, long strings breakable, text unchanged.
def test_170_137_table_cell_words():
    html = render(TABLE)
    for word in ("DEC-001", "APS-UC-026", "RSP-REQ-354", "a-b."):
        assert f'<span class="cell-word">{word}</span>' in html
    assert '<a href="page.html"><span class="cell-word">RSP-REQ-354</span></a>' in html
    assert '<span class="cell-long">https://example.com/a/very/long/path/that/never/ends?with=query&amp;and=more</span>' in html
    assert '<code class="cell-word">RSP-TST-137</code>' in html
    assert '<code class="cell-long">a-very-long-inline-code-token-value</code>' in html
    assert "<strong>bold</strong>" in html and "<em>em</em>" in html
    # Words without a break opportunity and compact indicator cells are left as plain text.
    assert "<td>✓</td>" in html and "<td>12</td>" in html and "<td>approved</td>" in html
    assert '<span class="cell-word">Short</span>' not in html
    # The text content is exactly what the renderer produced before the word classes.
    unmarked = re.sub(r' class="cell-(?:word|long)"', "", re.sub(r'<span class="cell-(?:word|long)">([^<]*)</span>',
                                                                  r"\1", html))
    assert text_of(unmarked) == text_of(html)
    assert "a-b." in text_of(html) and "a\\-b" not in html


def test_170_137_words_outside_tables_and_hostile_markup():
    html = render("Outside DEC-001 and https://example.com/a/very/long/path/that/never/ends.\n\n"
                  "| A |\n| - |\n| <script>alert('x-y')</script> [x](javascript:alert-1) |\n\n"
                  "```mermaid\nflowchart LR\n  A-B --> C\n```\n")
    assert "Outside DEC-001 and" in html and "cell-" not in html.split("<div", 1)[0]
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert "href=" not in html and "[x](javascript:alert-1)" in html
    assert "A-B --&gt; C" in html and "cell-word\">A-B" not in html


def test_170_137_many_narrow_columns_and_nesting():
    header = "| " + " | ".join(f"C{index}" for index in range(14)) + " |"
    rule = "|" + " --- |" * 14
    row = "| " + " | ".join("x-1" for _ in range(14)) + " |"
    html = render("\n".join((header, rule, row)) + "\n")
    assert html.count('<span class="cell-word">x-1</span>') == 14
    assert html.count('role="region"') == 1 and 'tabindex="0"' in html
