"""Resolve declared Markdown documents within their declaring source (M3.4, M3.5).

Items (M3.4) and the owning source's root configuration (M3.5) select documents.

The evaluator reads each selected document once through the declaring source's
confined root. Reference states, fixed-severity warnings and the document bytes
become evaluation facts; the portal generator only projects those facts.
"""

from dataclasses import dataclass, field
from hashlib import sha256
from posixpath import basename, dirname, join, normpath
import re
import unicodedata
from urllib.parse import unquote

from .configuration import CONFIG_PATH
from .filesystem import read_input, safe_segment
from .report import Problem, location

FILE_LIMIT = 1024 * 1024
TOTAL_LIMIT = 16 * 1024 * 1024
COUNT_LIMIT = 1000
REFERENCE_INVALID, SECTION_MISSING = "DOCUMENT_REFERENCE_INVALID", "DOCUMENT_SECTION_MISSING"
ASCII_SLUG = re.compile(r"[a-z0-9_-]*")
HEADING_TEXT = {"text", "text_special", "code_inline", "softbreak", "hardbreak"}


@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    slug: str
    anchor: str


@dataclass(frozen=True)
class DocumentFile:
    source: str
    path: str
    text: str
    size: int
    sha256: str


@dataclass
class DocumentFacts:
    files: dict = field(default_factory=dict)
    references: list = field(default_factory=list)
    # M3.5: [(source key, authored references)] for configurations declaring documents,
    # or None when no evaluated configuration declares the key (artifact tier).
    project: list | None = None


def declares(graph):
    """A run is document-aware when its evaluated graph carries the field."""
    return graph is not None and any("documents" in entry["record"] for entry in graph["artifacts"])


def warning_count(diagnostics):
    """Document warnings are restituted but never affect policy compliance."""
    return sum(item["code"] in (REFERENCE_INVALID, SECTION_MISSING) and item.get("outcome") != "waived"
               for item in diagnostics)


def slugify(text):
    """GitHub heading slug: lowercase, keep letters, marks, numbers, _ and -, spaces become -."""
    kept = []
    for character in text.lower():
        category = unicodedata.category(character)
        if character == " ":
            kept.append("-")
        elif character == "-" or category[0] in "LMN" or category == "Pc":
            kept.append(character)
    return "".join(kept)


def anchor_for(slug):
    """Map a slug onto the portal's safe local fragment alphabet."""
    if ASCII_SLUG.fullmatch(slug):
        return "h-" + slug
    return "u-" + sha256(slug.encode("utf-8")).hexdigest()[:24]


def headings(text):
    from .portal.render import markdown_parser

    tokens = markdown_parser().parse(text)
    seen = {}
    result = []
    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1]
        raw = "".join("\n" if child.type in {"softbreak", "hardbreak"} else child.content
                      for child in inline.children or () if child.type in HEADING_TEXT)
        base = slugify(raw)
        slug = base
        while slug in seen:
            seen[base] += 1
            slug = f"{base}-{seen[base]}"
        seen[slug] = 0
        result.append(Heading(int(token.tag[1]), " ".join(raw.split()), slug, anchor_for(slug)))
    return result


def title_of(text, path):
    for heading in headings(text):
        return heading.title or basename(path)
    return basename(path)


def parse_reference(declaring_path, value):
    """Return (logical path, fragment, reason); reason is None for a usable reference."""
    path, separator, fragment = value.partition("#")
    if separator:
        try:
            fragment = unquote(fragment, errors="strict")
        except UnicodeDecodeError:
            return None, None, "invalid"
        if not fragment:
            return None, None, "invalid"
    else:
        fragment = None
    if (not path or path.startswith("/") or any(char in path for char in "\\:?")
            or any(unicodedata.category(char) == "Cc" for char in path)):
        return None, None, "invalid"
    parts = path.split("/")
    if not all(part in (".", "..") or safe_segment(part) for part in parts):
        return None, None, "invalid"
    if any(part.casefold() == ".git" for part in parts):
        return None, None, "unsafe"
    if parts[-1] in (".", "..") or not parts[-1].lower().endswith(".md"):
        return None, None, "invalid"
    logical = normpath(join(dirname(declaring_path), path))
    if logical in (".", "..") or logical.startswith(("../", "/")):
        return None, None, "outside_source"
    return logical, fragment, None


def _read(root, logical, remaining):
    """Read one confined document; ordinary unavailability becomes a reason."""
    try:
        raw = read_input(root, logical, remaining, file_limit=FILE_LIMIT)
    except (FileNotFoundError, NotADirectoryError):
        return None, "missing"
    except Problem as exc:
        code = str(exc)
        if code == "PATH_UNSAFE":
            return None, "unsafe"
        if code in {"INPUT_FILE_LIMIT", "INPUT_TOTAL_LIMIT"}:
            return None, "limit"
        raise
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "encoding"
    if text.startswith("﻿"):
        return None, "encoding"
    return raw, text


def evaluate_documents(run, graph, roots, *, declarations=None, check=None):
    """Resolve configuration then item references in a deterministic shared order (M3.5 C3).

    ``declarations`` maps a source key to its root configuration's documents
    tuple, or None when that configuration has no documents key.
    """
    project = [(key, tuple(value)) for key, value in sorted((declarations or {}).items())
               if value is not None and key in roots]
    if not declares(graph) and not project:
        return None
    facts = DocumentFacts(project=project if project else None)
    failures = {}
    anchors = {}
    consumed = 0

    def resolve(source, logical):
        """Read an identity at most once; return its unavailability reason or None."""
        nonlocal consumed
        key = source, logical
        if key not in facts.files and key not in failures:
            if len(facts.files) >= COUNT_LIMIT:
                failures[key] = "limit"
            else:
                if check is not None:
                    check(source)
                raw, text = _read(roots[source], logical, TOTAL_LIMIT - consumed)
                if check is not None:
                    check(source)
                if raw is None:
                    failures[key] = text
                else:
                    consumed += len(raw)
                    facts.files[key] = DocumentFile(source, logical, text, len(raw), sha256(raw).hexdigest())
        return failures.get(key)

    try:
        for source, references in project:
            for index, value in enumerate(references):
                # Whole documents only: any fragment makes the target invalid (REQ-347).
                logical, _, reason = (None, None, "invalid") if "#" in value else parse_reference(CONFIG_PATH, value)
                if reason is None:
                    reason = resolve(source, logical)
                facts.references.append({
                    "origin": "configuration", "index": index, "reference": value, "source": source,
                    "path": logical, "fragment": None,
                    "state": "resolved" if reason is None else "target_unavailable", "reason": reason})
                if reason is not None:
                    run.add(REFERENCE_INVALID, location(source, CONFIG_PATH), None, severity="warning",
                            document={"reference": value, "reason": reason})
        for entry in graph["artifacts"] if graph is not None else ():
            record = entry["record"]
            declaring = entry["location"]
            source = declaring["source"]
            for index, value in enumerate(record.get("documents", ())):
                logical, fragment, reason = parse_reference(declaring["path"], value)
                row = {"artifact": record["id"], "index": index, "reference": value, "source": source,
                       "path": logical, "fragment": fragment, "state": "resolved", "reason": None}
                if reason is None:
                    key = source, logical
                    reason = resolve(source, logical)
                    if reason is None and fragment is not None:
                        if key not in anchors:
                            anchors[key] = {heading.slug for heading in headings(facts.files[key].text)}
                        if fragment not in anchors[key]:
                            reason = "section_missing"
                if reason is not None:
                    row["state"] = "section_missing" if reason == "section_missing" else "target_unavailable"
                    row["reason"] = reason
                    code = SECTION_MISSING if reason == "section_missing" else REFERENCE_INVALID
                    run.add(code, location(source, declaring["path"]), record["id"], severity="warning",
                            document={"reference": value, "reason": reason})
                facts.references.append(row)
    except (OSError, Problem):
        run.add("INPUT_UNREADABLE", location(source, logical))
    return facts


def project_tier(facts):
    """Project-document successor contracts apply when a configuration declares documents (C5)."""
    return facts is not None and facts.project is not None


def normalized(facts, committed=frozenset()):
    """Generator handoff member: bound files with text, every reference fact and, in the
    project tier, the configuration declarations themselves."""
    member = {
        "files": [{"source": item.source, "path": item.path, "size": item.size, "sha256": item.sha256,
                   "provenance": "committed_match" if key in committed else "unknown", "text": item.text}
                  for key, item in sorted(facts.files.items())],
        "references": [dict(row) for row in facts.references],
    }
    if facts.project is not None:
        member["project"] = [{"source": source, "references": list(references)}
                             for source, references in facts.project]
    return member


def evaluate_federation(run, bindings):
    """Apply the same stage to the authoritative or observed source-local graph."""
    federation = run.federation
    if run.integrity != "valid":
        return
    graph = run.graph if run.graph is not None else federation.observed_graph
    roots = {key: binding.root for key, binding in bindings.items()}
    declarations = {key: source.config.documents for key, source in federation.sources.items()
                    if source.config is not None and key in bindings}
    run.documents = evaluate_documents(run, graph, roots, declarations=declarations,
                                       check=lambda key: bindings[key].check())
