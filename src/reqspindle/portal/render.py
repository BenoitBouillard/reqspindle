"""Render only approved Markdown tokens into safe HTML fragments."""

from collections.abc import Callable
from dataclasses import dataclass
from html import escape
import re
from urllib.parse import urlsplit

from markupsafe import Markup

from ..schema import uri
from markdown_it import MarkdownIt


def markdown_parser():
    return MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])

_TAGS = frozenset({
    "p", "h1", "h2", "h3", "h4", "h5", "h6", "em", "strong", "s", "ul", "ol",
    "li", "table", "thead", "tbody", "tr", "th", "td", "blockquote",
})
_UNSAFE_URL = re.compile(r"[\\\x00-\x20\x7f]|%(?:[01][0-9a-f]|7f|5c)", re.IGNORECASE)
_LOCAL_ROUTE = re.compile(r"(?:\.\./)*(?:[a-z0-9_.-]+/)*[a-z0-9_.-]+(?:#[a-z0-9_-]+)?")
# Table cell words (M3.6 A2): a short word containing a break opportunity stays whole;
# a very long word may break anywhere. The threshold is a delegated presentation detail.
_CELL_WORD_LIMIT = 24
_CELL_SPLIT = re.compile(r"(\s+)")
_CELL_BREAK = re.compile(r"[-\u2010-\u2015/?]")


def _cell_text(text):
    """Escape a parsed text token of a table cell, marking word wrapping without changing the text."""
    pieces = []
    for part in _CELL_SPLIT.split(text):
        if not part or part.isspace():
            pieces.append(escape(part))
        elif len(part) > _CELL_WORD_LIMIT:
            pieces.append('<span class="cell-long">' + escape(part) + "</span>")
        elif _CELL_BREAK.search(part):
            pieces.append('<span class="cell-word">' + escape(part) + "</span>")
        else:
            pieces.append(escape(part))
    return "".join(pieces)


@dataclass(frozen=True)
class Media:
    url: str | None = None
    status: str | None = None


def safe_external_url(url):
    if _UNSAFE_URL.search(url) or not uri(url):
        return False
    try:
        split = urlsplit(url)
        return split.scheme in {"http", "https"} and bool(split.hostname) and split.username is None
    except ValueError:
        return False


def _local_url(url):
    if url is None or not _LOCAL_ROUTE.fullmatch(url):
        return False
    parts = url.partition("#")[0].split("/")
    while parts and parts[0] == "..":
        parts.pop(0)
    return bool(parts) and all(part not in {".", ".."} for part in parts)


def leading_heading(body: str) -> bool:
    """True when the first displayed Markdown block is a heading (a genuine leading title, M3.6 A5)."""
    tokens = markdown_parser().parse(body)
    return bool(tokens) and tokens[0].type == "heading_open"


def render_markdown(body: str, *, resolve_link: Callable[[str], str | None],
                    resolve_image: Callable[[str], Media], shift: int = 2,
                    heading_ids: tuple[str, ...] | None = None, title: list | None = None,
                    levels: tuple[int, ...] | None = None) -> Markup:
    """Convert Markdown data through a closed tag and attribute allowlist.

    Engineering documents shift headings so that their authored hierarchy starts below the page
    title and carry the safe heading identifiers computed by `reqspindle.documents.headings`, in
    document order. When `title` is a list and the document has a genuine leading heading, that
    heading's inline content is appended to it and omitted from the body; its identifier is
    consumed so that later anchors are unchanged. `levels`, when given, sets the rendered level of
    each displayed heading in order (the promoted title excluded) instead of the uniform `shift`.
    """
    pieces = []
    link_tags = []
    heading_tags = []
    cells = 0
    anchors = iter(heading_ids or ())
    rendered_levels = iter(levels or ())

    def emit(token):
        nonlocal cells
        kind = token.type
        if kind == "inline":
            for child in token.children or ():
                emit(child)
        elif kind == "text" and cells:
            pieces.append(_cell_text(token.content))
        elif kind in {"text", "html_inline", "html_block", "text_special"}:
            pieces.append(escape(token.content))
        elif kind in {"fence", "code_block"}:
            if kind == "fence" and token.info.split()[:1] == ["mermaid"]:
                pieces.append('<section class="mermaid-diagram" aria-label="Mermaid diagram">'
                              '<details class="diagram-source"><summary>Diagram source</summary><pre><code>'
                              + escape(token.content) + '</code></pre></details></section>\n')
            else:
                pieces.append("<pre><code>" + escape(token.content) + "</code></pre>\n")
        elif kind == "code_inline":
            word = ("" if not cells or not token.content.strip() else
                    ' class="cell-long"' if len(token.content) > _CELL_WORD_LIMIT else
                    ' class="cell-word"' if _CELL_BREAK.search(token.content) else "")
            pieces.append("<code" + word + ">" + escape(token.content) + "</code>")
        elif kind in {"hardbreak", "softbreak", "hr"}:
            pieces.append({"hardbreak": "<br>\n", "softbreak": "\n", "hr": "<hr>\n"}[kind])
        elif kind == "link_open":
            href = token.attrGet("href") or ""
            target = resolve_link(href)
            if _local_url(target):
                tag = "a"
                pieces.append('<a href="' + escape(target) + '">')
            elif safe_external_url(href):
                tag = "a"
                pieces.append('<a href="' + escape(href) +
                              '" target="_blank" rel="noopener noreferrer">')
            else:
                tag = "span"
                pieces.append('<span class="unavailable-link" title="Link unavailable">')
            link_tags.append(tag)
        elif kind == "link_close":
            tag = link_tags.pop()
            pieces.append((" (link unavailable)" if tag == "span" else "") + "</" + tag + ">")
        elif kind == "image":
            src = token.attrGet("src") or ""
            media = resolve_image(src)
            description = escape(token.content)
            if _local_url(media.url):
                pieces.append('<img loading="lazy" src="' + escape(media.url) + '" alt="' + description + '">')
            else:
                label = escape(media.status or "Image unavailable")
                pieces.append('<span class="unavailable-image">' + description + " (" + label + ")</span>")
        elif token.tag in _TAGS and token.nesting in {-1, 1}:
            if token.hidden:
                return
            attributes = ""
            if token.tag == "ol" and token.nesting == 1:
                start = token.attrGet("start")
                if isinstance(start, int) or (isinstance(start, str) and re.fullmatch(r"[0-9]+", start)):
                    attributes = f' start="{start}"'
            close = "/" if token.nesting == -1 else ""
            tag = token.tag
            if re.fullmatch(r"h[1-6]", tag):
                if levels is None:
                    tag = "h" + str(min(6, int(tag[1]) + shift))
                elif not close:
                    tag = "h" + str(next(rendered_levels))
                    heading_tags.append(tag)
                else:
                    tag = heading_tags.pop()
                if heading_ids is not None and not close:
                    anchor = next(anchors)
                    if not re.fullmatch(r"[hu]-[a-z0-9_-]*", anchor):
                        raise ValueError("Unsafe heading identifier")
                    attributes = f' id="{anchor}"'
            if tag in {"th", "td"}:
                cells += -1 if close else 1
            if tag == "table" and not close:
                pieces.append('<div class="markdown-table" role="region" aria-label="Markdown table" tabindex="0">')
            pieces.append("<" + close + tag + attributes + ">")
            if tag == "table" and close:
                pieces.append("</div>")
        elif token.content:
            pieces.append(escape(token.content))

    tokens = markdown_parser().parse(body)
    if title is not None and tokens and tokens[0].type == "heading_open":
        next(anchors, None)
        emit(tokens[1])
        title.append(Markup("".join(pieces)))
        pieces.clear()
        tokens = tokens[3:]
    for token in tokens:
        emit(token)
    return Markup("".join(pieces))
