"""Render the portal shell, artifact pages and projected record indexes."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from importlib.resources import files
import json
from posixpath import dirname, relpath
from urllib.parse import unquote, urlencode

from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape

from ..configuration import identity_key
from ..documents import headings, title_of
from ..report import render_json
from ..schema import TYPES
from .data import write_portal_data
from .identity import GENERATION_FILE, generation_proof, route_for_artifact, route_for_document
from .inventory import InventoryEntry, StageSink
from .media import reference
from .render import Media, leading_heading, render_markdown, safe_external_url
from .options import source_link

ENVIRONMENT = Environment(
    loader=PackageLoader("reqspindle.portal", "templates"),
    autoescape=select_autoescape(("html",)),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)
NAVIGATION = (
    ("Project", (
        ("index.html", "Overview", "layout-dashboard"),
        ("catalogue/index.html", "All artifacts", "library-big"),
        ("documents/index.html", "Documents", "file-text"),
    )),
    ("Engineering", (
        ("catalogue/actor/index.html", "Actors", "users"),
        ("catalogue/use_case/index.html", "Use cases", "workflow"),
        ("catalogue/requirement/index.html", "Requirements", "list-checks"),
        ("catalogue/component/index.html", "Components", "boxes"),
        ("catalogue/interface/index.html", "Interfaces", "plug"),
        ("catalogue/decision/index.html", "Decisions", "git-pull-request"),
        ("catalogue/risk/index.html", "Risks", "triangle-exclamation-point"),
    )),
    ("Verification", (
        ("traceability/index.html", "Traceability", "grid-2x2-check"),
        ("catalogue/test_case/index.html", "Test cases", "clipboard-check"),
        ("catalogue/test_execution/index.html", "Test executions", "flask-conical"),
    )),
    ("Exploration", (
        ("graph/index.html", "Relationships", "network"),
        ("decomposition/index.html", "Decomposition", "list-tree"),
    )),
    ("Project management", (("catalogue/release/index.html", "Releases", "tag"),)),
    ("Project health", (
        ("diagnostics/index.html", "Diagnostics", "activity"),
        ("rules/index.html", "Rules & policies", "shield-check"),
        ("waivers/index.html", "Waivers", "shield-off"),
    )),
)
NAVIGATION_LABELS = {route: label for _, links in NAVIGATION for route, label, _ in links}
NAVIGATION_LABELS["sources/index.html"] = "Sources"
NAVIGATION_LABELS["search/index.html"] = "Search"
DETAIL_ANCHORS = frozenset({"overview", "authored", "relationships", "diagnostics",
                            "provenance", "availability", "normalized"})
HEADLINE_TYPES = ("requirement", "test_case", "use_case")
LIFECYCLE = (
    ("draft", "Draft"), ("in_review", "In review"), ("approved", "Approved"), ("obsolete", "Obsolete"),
)
HEALTH_FACTS = (
    "Engineering integrity", "Blocking errors", "Warnings", "Policy compliance",
    "Validation outcome", "Evaluation",
)
SUMMARY_FACTS = (
    "Validation outcome", "Blocking errors", "Warnings", "Engineering integrity",
    "Policy compliance", "Evaluation", "Diagnostic completeness", "Projection",
)
STATE_ICONS = {
    "success": "circle-check", "valid": "circle-check", "compliant": "circle-check",
    "complete": "circle-check", "eligible": "circle-check",
    "invalid": "circle-x", "failure": "circle-x", "non compliant": "circle-x", "ineligible": "circle-x",
    "incomplete": "triangle-exclamation-point", "diagnostic only": "triangle-exclamation-point",
    "not evaluated": "circle-question-mark", "unknown": "circle-question-mark",
}
SEVERITY_ICONS = {"error": "circle-x", "warning": "triangle-exclamation-point", "info": "info"}


def _status_icons(status):
    icons = {name: STATE_ICONS.get(str(status[name]).lower(), "circle-question-mark")
             for name in (*SUMMARY_FACTS, "Portal mode", "Qualification if activated")}
    for name, severity in (("Blocking errors", "error"), ("Warnings", "warning")):
        count = status[name]
        if isinstance(count, int):
            icons[name] = SEVERITY_ICONS[severity] if count else "circle-check"
    if status["Portal mode"] == "engineering":
        icons["Portal mode"] = "info"
    return icons


def _dashboard(graph):
    available = graph is not None
    counts = Counter()
    lifecycle = Counter()
    if available:
        for entry in graph["artifacts"]:
            record = entry["record"]
            counts[record["type"]] += 1
            if record["type"] == "requirement":
                lifecycle[record["status"]] += 1

    def indicator(kind, route, label, icon, count):
        return {"kind": kind, "route": route, "label": label, "icon": icon,
                "count": count if available else None}

    types = {}
    for _, links in NAVIGATION:
        for route, label, icon in links:
            parts = route.split("/")
            if len(parts) == 3 and parts[0] == "catalogue":
                kind = parts[1]
                types[kind] = indicator(kind, route, label, icon, counts[kind])
    relationships = sum(map(len, graph["incoming"].values())) if available else None
    headline = [types[kind] for kind in HEADLINE_TYPES]
    headline.append(indicator("relationships", "graph/index.html", "Relationships", "network", relationships))

    segments = []
    start = 0
    for state, label in LIFECYCLE:
        count = lifecycle[state]
        segments.append({"state": state, "label": label, "start": start,
                         "count": count if available else None,
                         "route": f"catalogue/requirement/index.html?status={state}"})
        start += count
    return {"empty": available and not graph["artifacts"],
            "headline": headline, "other_types": [row for kind, row in types.items() if kind not in HEADLINE_TYPES],
            "lifecycle": segments, "requirement_total": counts["requirement"] if available else None}


def _location(path, title, record):
    base, pagination, number = path.partition("/p/")
    section = (f'catalogue/{record["type"]}/index.html' if record else
               f"{base}/index.html" if pagination else path)
    if path == "index.html":
        return section, ((None, "Overview"),)
    crumbs = [("index.html", "Overview")]
    if path.startswith("documents/") and path != "documents/index.html":
        crumbs.append(("documents/index.html", "Documents"))
        crumbs.append((None, "Tree" if path == "documents/tree.html" else title))
        return "documents/index.html", crumbs
    if section.startswith("catalogue/") and section != "catalogue/index.html":
        crumbs.append(("catalogue/index.html", "All artifacts"))
    label = NAVIGATION_LABELS.get(section, title)
    if record or pagination:
        crumbs.append((section, label))
        label = record["id"] if record else f"Page {number.removesuffix('.html')}"
    crumbs.append((None, label))
    return section if section in NAVIGATION_LABELS else "index.html", crumbs


@dataclass(frozen=True)
class Row:
    anchor: str
    title: str
    subtitle: str | None = None
    data: str | None = None
    url: str | None = None
    related: tuple[str, str] | None = None
    icon: str | None = None


def _bytes(name):
    return files("reqspindle.portal").joinpath("templates", name).read_bytes()


def _asset(sink, name, suffix):
    data = _bytes(name)
    return sink.write(f"assets/{sha256(data).hexdigest()}.{suffix}", data)


def _status(proof):
    semantic = proof["input"]
    facts = semantic["facts"]
    validation = facts["validation"]
    provenance = facts["provenance"]
    sources = provenance["sources"] or ()
    source = sources[0] if sources else None
    summary = validation["summary"]
    restitution = validation["restitution"]
    counts = restitution["diagnostic_counts"]
    qualification = facts["qualification"]
    federation = facts.get("federation")
    return (
        ("Portal mode", semantic["mode"].replace("_", " ")),
        ("Validation outcome", validation["status"]),
        ("Artifacts", summary["artifacts"]),
        ("Source files", summary["files"]),
        ("Blocking errors", summary["errors"]),
        ("Warnings", summary["warnings"]),
        ("Information", summary["infos"]),
        ("Waived diagnostics", summary["waived"]),
        ("Engineering integrity", validation["integrity"].replace("_", " ")),
        ("Policy compliance", validation["policy_compliance"].replace("_", " ")),
        ("Evaluation", "Complete" if validation["evaluation_complete"] else "Incomplete"),
        ("Diagnostic restitution", f'{counts["exported"]} of {counts["detected"]} available'),
        ("Diagnostic completeness", "Complete" if restitution["diagnostics_complete"] else "Incomplete"),
        ("Projection", "Complete" if facts["projection_complete"] else "Incomplete"),
        ("Source", len(sources) if federation else source["key"] if source else "Unavailable"),
        ("Git revision", "See Sources" if federation else source["commit"] if source else "Unavailable"),
        ("Source state", provenance["cleanliness"]),
        ("Publication policy", qualification["policy"].replace("_", " ")),
        ("Qualification if activated", "Eligible" if qualification["conditional_eligible"]
         else "Ineligible"),
    )


def _diagnostic_rows(records, routes):
    for ordinal, record in enumerate(records):
        identity = record["artifact_id"]
        subtitle = " · ".join((record["severity"].capitalize(), record["code"],
                               record.get("outcome") or "No outcome"))
        route = routes.get(identity)
        if route is None:
            subtitle += f' · {identity or "No artifact"}'
        yield Row(f"diagnostic-{ordinal}", record["message"], subtitle, _json(record),
                  related=(route, identity) if route else None,
                  icon=SEVERITY_ICONS.get(record["severity"], "info"))


def _json(value):
    return render_json(value).decode("utf-8")


def _catalogue_columns(specification, kind):
    layouts = specification["layouts"]
    defaults, optional = layouts[kind]
    if not kind:
        optional = list(dict.fromkeys(
            name for layout in layouts.values() for group in layout for name in group if name not in defaults
        ))
    return [
        {"key": name, "default": name in (*defaults, "id", "title"), **specification["columns"][name],
         "types": [key for key, layout in layouts.items() if key and any(name in group for group in layout)]}
        for name in ("id", "title", *defaults, "description", "tags", *optional)
    ]


def _document_tree(groups):
    """Keep the supplied source order and sort directories and files within each source."""
    def freeze(node):
        return {"name": node["name"], "dirs": [freeze(node["dirs"][key]) for key in sorted(node["dirs"])],
                "files": sorted(node["files"], key=lambda row: row["path"])}

    sources = []
    for source, rows in groups.items():
        root = {"name": source, "dirs": {}, "files": []}
        for row in rows:
            node = root
            *parents, _ = row["path"].split("/")
            for name in parents:
                node = node["dirs"].setdefault(name, {"name": name, "dirs": {}, "files": []})
            node["files"].append(row)
        sources.append(freeze(root))
    return sources


def _outline_levels(items):
    """Rendered levels below the page title: two plus each heading's depth in the authored outline.

    The depth is computed exactly as the Contents nesting, so a leading H1 followed by an H2 and
    another H1, or an authored jump from H2 to H4, never yields a skipped level (M3.6 F-03).
    """
    stack, levels = [], []
    for item in items:
        while stack and stack[-1] >= item.level:
            stack.pop()
        levels.append(min(6, 2 + len(stack)))
        stack.append(item.level)
    return tuple(levels)


def _contents(items):
    """Nest heading links by level for the document table of contents."""
    root = {"level": 0, "children": []}
    stack = [root]
    for item in items:
        node = {"level": item.level, "title": item.title or "Untitled section", "anchor": item.anchor,
                "children": []}
        while stack[-1]["level"] >= item.level:
            stack.pop()
        stack[-1]["children"].append(node)
        stack.append(node)
    return root["children"]


def render_status_pages(normalized, sink: StageSink, *, generator_version, media=None):
    """Emit portable consultation pages into an owned sink."""
    css = _asset(sink, "status.css", "css")
    js = _asset(sink, "portal.js", "js")
    head_js = _asset(sink, "head.js", "js")
    graph_js = _asset(sink, "graph-canvas.js", "js")
    mermaid_js = _asset(sink, "mermaid.js", "js")
    icons = _asset(sink, "icons.svg", "svg")
    notices = sink.write("third-party-notices.txt", b"\n".join(
        _bytes(name) for name in ("THIRD_PARTY_NOTICE.txt", "LUCIDE_LICENSE_NOTICE.txt", "CYTOSCAPE_LICENSE_NOTICE.txt", "MERMAID_LICENSE_NOTICE.txt")
    ))
    template = _bytes("status.html")
    template_entry = InventoryEntry("status.html", len(template), sha256(template).hexdigest())
    catalogue_spec = _bytes("catalogue.json")
    catalogue_template = InventoryEntry("catalogue.json", len(catalogue_spec), sha256(catalogue_spec).hexdigest())
    catalogue_specification = json.loads(catalogue_spec)
    proof, encoded, generation_id = generation_proof(
        normalized, generator_version=generator_version, assets=(css, js, head_js, graph_js, mermaid_js, icons, notices),
        templates=(template_entry, catalogue_template),
    )
    sink.write(GENERATION_FILE, encoded)
    texts = {(row["source"], row["path"]): row["text"]
             for row in normalized.get("documents", {}).get("files", ())}
    bootstrap = write_portal_data(proof, generation_id, sink, texts)
    render = ENVIRONMENT.get_template("status.html")
    semantic = proof["input"]
    status = dict(_status(proof))
    status_icons = _status_icons(status)
    project = semantic["facts"]["provenance"]["project"]
    federation = semantic["facts"].get("federation")
    sources = {source["key"]: source for source in semantic["facts"]["provenance"]["sources"]}
    source_options = federation["source_options"] if federation else {}
    navigation = NAVIGATION
    if federation:
        group, links = navigation[0]
        navigation = ((group, (*links, ("sources/index.html", "Sources", "file-code"))), *navigation[1:])
    theme = semantic["options"]["presentation.theme"]["value"]
    size = semantic["options"]["presentation.page_size"]["value"]
    graph = semantic["graph"]
    entries = graph["artifacts"] if graph is not None else ()
    coverage = semantic["coverage"]
    coverage_by_id = {row["requirement_id"]: row for row in coverage["requirements"]} if coverage else {}
    coverage_policy = {row["requirement_id"]: row for row in semantic["coverage_policy"] or ()}
    routes = {entry["record"]["id"]: route_for_artifact(entry["record"]["id"]) for entry in entries}
    if len(set(routes.values())) != len(routes):
        raise ValueError("Artifact route collision")

    def page(path, title, *, unavailable=None, rows=(), first_row=1, pages=(),
             rows_title="Records", record=None, source_urls=(), authored_urls=(),
             dashboard=None, columns=None, detail=None, document=None, document_catalogue=None,
             project_documents=None):
        segments = path.split("/")
        view = "artifact" if record else "document" if document else segments[0]
        artifact_type = segments[1] if view == "catalogue" and segments[1] in TYPES else ""
        if view not in {"artifact", "document", "catalogue", "diagnostics", "rules", "waivers", "graph",
                        "decomposition", "traceability", "search"}:
            view = ""
        active_section, breadcrumbs = _location(path, title, record)
        html = render.render(
            title=title, theme=theme, generation_id=generation_id, css=css.path, navigation=navigation,
            active_section=active_section, breadcrumbs=breadcrumbs, project=project or "ReqSpindle",
            generator_version=generator_version, summary_facts=HEALTH_FACTS if dashboard else SUMMARY_FACTS,
            dashboard=dashboard, coverage=coverage["global"] if coverage else None,
            federation=federation,
            bootstrap=bootstrap, js=js.path, head_js=head_js.path, graph_js=graph_js.path, mermaid_js=mermaid_js.path, icons=icons.path, notices=notices.path,
            status_icons=status_icons, view=view, artifact_id=record["id"] if record else "",
            artifact_type=artifact_type, source_urls=source_urls, authored_urls=authored_urls,
            page=path, href=lambda target: relpath(target, dirname(path) or "."), status=status,
            rows=rows, rows_title=rows_title, first_row=first_row,
            pages=pages, unavailable=unavailable, record=record, graph_available=graph is not None,
            page_size=size, columns=columns, detail=detail, document=document,
            document_catalogue=document_catalogue, project_documents=project_documents,
        )
        sink.write(path, html.encode("utf-8"))

    def listing(base, title, rows, *, empty):
        def page_path(number):
            return f"{base}/index.html" if number == 1 else f"{base}/p/{number}.html"

        ceiling = max(1, (len(rows) + size - 1) // size)
        for number in range(1, ceiling + 1):
            start = (number - 1) * size
            neighbours = sorted({1, ceiling, max(1, number - 1), number, min(ceiling, number + 1)})
            pagination = tuple((page_path(neighbour), neighbour) for neighbour in neighbours)
            page(page_path(number), title, rows=rows[start:start + size], first_row=start + 1,
                 pages=pagination if ceiling > 1 else (), unavailable=empty if not rows else None,
                 rows_title=title)

    # Engineering documents (M3.4): facts and bytes come only from the bound input.
    bound = normalized["documents"] if "documents" in normalized else {"files": (), "references": ()}
    document_files = {(row["source"], row["path"]): row for row in bound["files"]}
    document_routes = {key: route_for_document(*key) for key in document_files}
    if len(set(document_routes.values())) != len(document_routes):
        raise ValueError("Document route collision")
    document_headings = {key: headings(row["text"]) for key, row in document_files.items()}
    document_titles = {key: title_of(row["text"], row["path"]) for key, row in document_files.items()}
    # Project documents (M3.5): configuration declarations bound in the input, grouped by source.
    project_rows = [row for row in bound["references"] if "origin" in row]
    project_identities = dict.fromkeys((row["source"], row["path"]) for row in project_rows
                                      if row["state"] == "resolved")
    project_groups = []
    for declaration in bound.get("project", ()):
        if not declaration["references"]:
            continue
        seen, items = set(), []
        for row in project_rows:
            if row["source"] != declaration["source"]:
                continue
            key = row["source"], row["path"]
            if row["state"] == "resolved":
                if key in seen:
                    continue
                seen.add(key)
                items.append({"route": document_routes[key], "title": document_titles[key], "path": key[1],
                              "reference": row["reference"], "reason": None})
            else:
                items.append({"route": None, "title": None, "path": None, "reference": row["reference"],
                              "reason": row["reason"].replace("_", " ")})
        project_groups.append({"source": declaration["source"], "items": items})
    project_documents = {"groups": project_groups, "federated": bool(federation)} if project_groups else None

    page("index.html", project or "Project overview", dashboard=_dashboard(graph),
         project_documents=project_documents)
    if federation:
        source_rows = [
            Row("scope", federation["context"],
                "Collection complete" if federation["collection_complete"] else "Collection incomplete"),
        ]
        for key, source in sources.items():
            template = source_options.get(key, {}).get("revision_url")
            url = source_link(template, source=key, revision=source["commit"]) if template and source["commit"] else None
            source_rows.append(Row(key, key, f'{source["outcome"]} · {source["workspace"]}', _json(source), url))
        source_rows.extend(
            Row(f'dependency-{index}', f'{edge["source"]} → {edge["target"]}', "Authored source dependency")
            for index, edge in enumerate(federation["dependencies"])
        )
        if graph is None:
            source_rows.extend(
                Row(f'observation-{index}', f'{edge["artifact"]} → {edge["relationship"]["target"]}',
                    "Observed relationship", _json(edge))
                for index, edge in enumerate(federation["observed_edges"] or ())
            )
        listing("sources", "Sources", source_rows, empty="Sources are unavailable.")
    diagnostics = tuple(_diagnostic_rows(semantic["diagnostics"], routes))
    listing("diagnostics", "Diagnostics", diagnostics, empty="No selected diagnostics are available.")

    policy_settings = {row["rule"]: row for row in semantic["settings"] or ()}
    policy_results = {row["rule"]: row for row in semantic["results"] or ()}
    rule_rows = tuple(
        Row(f"rule-{ordinal}", rule["code"], rule["description"], _json({
            "definition": rule,
            "effective_settings": policy_settings.get(rule["code"]),
            "evaluation": policy_results.get(rule["code"]),
        }))
        for ordinal, rule in enumerate(semantic["catalogue"])
    )
    listing("rules", "Rules and policies", rule_rows, empty="Rules are unavailable.")
    usages = {identity_key(row["key"]): row["usage"] for row in semantic["waiver_usage"] or ()}
    waiver_rows = tuple(
        Row(f"waiver-{ordinal}", waiver["rule"],
            f'{waiver["artifact"]} · {usages[identity_key(waiver)]}', _json(waiver),
            routes.get(waiver["artifact"]))
        for ordinal, waiver in enumerate(semantic["waivers"] or ())
    )
    listing("waivers", "Waivers", waiver_rows, empty=(
        "Waiver declarations are unavailable." if semantic["waivers"] is None
        else "No waiver declarations."
    ))
    provenance_rows = [Row("source-provenance", "Source provenance",
                           data=_json(semantic["facts"]["provenance"]))]
    listing("provenance", "Provenance", provenance_rows, empty="Provenance is unavailable.")

    unavailable = "Engineering graph is unavailable." if graph is None else None
    for name in ("", *sorted(TYPES)):
        directory = f"catalogue/{name}" if name else "catalogue"
        label = "Requirements" if name == "requirement" else name.replace("_", " ").capitalize() or "Artifacts"
        page(f"{directory}/index.html", label, unavailable=unavailable,
             columns=_catalogue_columns(catalogue_specification, name))
    page("graph/index.html", "Relationship graph", unavailable=unavailable)
    page("decomposition/index.html", "Requirement hierarchy", unavailable=unavailable)
    if federation and graph is not None and coverage is None:
        rows = [
            Row(f"observation-{index}", f'{edge["artifact"]} → {edge["relationship"]["target"]}',
                "Observed direct verification", _json(edge), routes.get(edge["artifact"]))
            for index, edge in enumerate(federation["observed_edges"] or ())
            if edge["relationship"]["type"] == "verifies"
        ]
        page("traceability/index.html", "Traceability", rows=rows,
             unavailable="Global coverage is unavailable in source-local consultation.")
    else:
        page("traceability/index.html", "Traceability",
             unavailable="Traceability is unavailable." if graph is None else None)

    by_id = {entry["record"]["id"]: entry for entry in entries}
    selected = {}
    for ordinal, diagnostic in enumerate(semantic["diagnostics"]):
        selected.setdefault(diagnostic["artifact_id"], []).append((ordinal, diagnostic))
    artifact_files = {}
    for entry in entries:
        loc = entry["location"]
        key = (loc["source"], loc["path"]) if federation else loc["path"]
        artifact_files.setdefault(key, []).append(entry["record"]["id"])
    resource_rows = {(row["source"], row["path"]) if federation else row["path"]: row
                     for row in semantic["resources"]}

    references_by_item = {}
    declarations = {}
    for row in bound["references"]:
        if "origin" in row:  # configuration declarations have no declaring item (M3.5)
            continue
        references_by_item.setdefault(row["artifact"], []).append(row)
        if row["state"] != "target_unavailable":  # resolved or section_missing: the document is bound
            declarations.setdefault((row["source"], row["path"]), []).append(row)

    def section(key, fragment):
        """Heading with the exact slug of a percent-decoded fragment, if any."""
        try:
            slug = unquote(fragment, errors="strict")
        except UnicodeDecodeError:
            return None
        return next((item for item in document_headings[key] if slug and item.slug == slug), None)

    def link_resolver(source_key, origin, page_path, current=None):
        def resolve(value):
            target, separator, anchor = value.partition("#")
            fragment = anchor
            if target in routes:
                if separator and anchor not in DETAIL_ANCHORS:
                    return None
                destination = routes[target]
            elif not target and separator:
                destination = page_path
                if current is not None:
                    heading = section(current, anchor)
                    if heading is None:
                        return None
                    fragment = heading.anchor
                elif anchor not in DETAIL_ANCHORS:
                    return None
            else:
                logical = reference(origin, target, allow_parent=True)
                key = (source_key, logical)
                if key in document_routes:
                    destination = document_routes[key]
                    if separator:
                        heading = section(key, anchor)
                        if heading is None:
                            return None
                        fragment = heading.anchor
                else:
                    if separator and anchor not in DETAIL_ANCHORS:
                        return None
                    matches = artifact_files.get(key if federation else logical, ())
                    if len(matches) != 1:
                        return None
                    destination = routes[matches[0]]
            return relpath(destination, dirname(page_path)) + separator + fragment

        return resolve

    def image_resolver(source_key, origin, used, *, allow_parent=False):
        def resolve(value):
            logical = reference(origin, value, allow_parent=allow_parent)
            media_key = (source_key, logical) if federation else logical
            resolved = (media or {}).get(media_key)
            if resolved and resolved.url:
                used[media_key] = resource_rows[media_key]
            return resolved or Media(status="Image omitted: local raster authorization required")

        return resolve

    def source_url(source, name, path=None):
        template = (source_options.get(source["key"], {}).get(name) if federation
                    else semantic["options"][f"source_links.{name}"]["value"])
        if not template or not source["commit"]:
            return None
        try:
            return source_link(template, source=source["key"], revision=source["commit"], path=path)
        except ValueError:
            return None

    source_order = bound.get("source_order", sorted({source for source, _ in document_files}))
    catalogue_groups = {source: [] for source in source_order}
    project_rank = {key: index for index, key in enumerate(project_identities)}
    for key in sorted(document_files, key=lambda key: (
            project_rank.get(key, len(project_rank)), document_titles[key], key[1])):
        source, path = key
        catalogue_groups[source].append(
            {"title": document_titles[key], "source": source, "path": path, "route": document_routes[key]})
    empty_documents = ("Engineering documents are unavailable." if graph is None
                       else "No documents are selected.")
    for mode, path, title in (("list", "documents/index.html", "Documents"),
                              ("tree", "documents/tree.html", "Documents tree")):
        page(path, title, unavailable=None if catalogue_groups else empty_documents,
             document_catalogue={"mode": mode, "groups": catalogue_groups,
                                 "tree": _document_tree(catalogue_groups) if mode == "tree" else ()})
    page("search/index.html", "Search", unavailable=(
        "Search is unavailable because the engineering graph is unavailable." if graph is None else None))

    for key, row in document_files.items():
        path = document_routes[key]
        source = sources[key[0]]
        used = {}
        items = document_headings[key]
        # A genuine leading heading becomes the page title (M3.6 A5); the remaining headings
        # follow their authored outline from level two, without a skipped level (F-03).
        title_html = []
        rest = items[1:] if items and leading_heading(row["text"]) else items
        body = render_markdown(row["text"], resolve_link=link_resolver(key[0], key[1], path, key),
                               resolve_image=image_resolver(key[0], key[1], used, allow_parent=True),
                               heading_ids=tuple(item.anchor for item in items),
                               levels=_outline_levels(rest), title=title_html)
        referring = []
        for declaration in declarations.get(key, ()):
            fragment = declaration["fragment"]
            heading = section(key, fragment) if declaration["state"] == "resolved" and fragment is not None else None
            if declaration["state"] == "section_missing":
                scope = f"Section unavailable: #{fragment} (section missing)"
            else:
                scope = f"Section: {heading.title or heading.slug}" if heading else "Whole document"
            referring.append({
                "route": routes[declaration["artifact"]], "id": declaration["artifact"],
                "title": by_id[declaration["artifact"]]["record"]["title"],
                "scope": scope, "anchor": heading.anchor if heading else None,
                "unavailable": declaration["state"] == "section_missing",
            })
        committed = row["provenance"] == "committed_match"
        links = [(url, label) for url, label in (
            (source_url(source, "file_url", key[1]), "Committed source file"),
            (source_url(source, "revision_url"), "Committed revision"),
        ) if url]
        page(path, document_titles[key], document={
            "source": key[0], "path": key[1], "contents": _contents(rest), "body": body,
            "title_html": title_html[0] if title_html else None,
            "title_anchor": items[0].anchor if title_html else None,
            "referring": referring, "text": row["text"], "committed": committed, "links": links,
            "project": key in project_identities,
            "media": list(used.values()),
            "provenance": {"Source": key[0], "Path": key[1], "Revision": source["commit"] or "Unavailable",
                           "Workspace": source["workspace"], "Size": f'{row["size"]} bytes',
                           "SHA-256": row["sha256"],
                           "Committed match": "Established" if committed else "Not established as committed"},
        })
    external = {}
    if federation:
        for edge in federation["edge_states"]:
            if edge["state"] == "external":
                external.setdefault(edge["artifact"], []).append(edge["relationship"])
    for identity, entry in by_id.items():
        path = routes[identity]
        record = entry["record"]
        location = entry["location"]
        outgoing = record.get("relationships", ())
        incoming = graph["incoming"][identity]
        related_groups = {}

        def add_edge(direction, kind, source, target, peer):
            label = {
                ("actor", "Incoming", "involves"): "Associated use cases",
                ("use_case", "Outgoing", "involves"): "Actors",
                ("use_case", "Incoming", "addresses"): "Associated requirements",
                ("component", "Incoming", "allocated_to"): "Allocated requirements",
                ("decision", "Outgoing", "documents"): "Documented elements",
                ("test_case", "Outgoing", "verifies"): "Verified requirements",
                ("test_execution", "Outgoing", "executes"): "Test case",
            }.get((record["type"], direction, kind))
            if record["type"] == "requirement":
                label = {
                    ("Outgoing", "derives_from"): "Derived from",
                    ("Incoming", "derives_from"): "Derived requirements",
                    ("Incoming", "verifies"): "Verified by",
                }.get((direction, kind))
                if direction == "Outgoing" and kind == "addresses" and by_id[peer]["record"]["type"] == "use_case":
                    label = "Addresses use cases"
                if direction == "Outgoing" and kind == "allocated_to" and by_id[peer]["record"]["type"] == "component":
                    label = "Allocated to components"
            related_groups.setdefault((direction, kind, label or kind.replace("_", " ").capitalize()), []).append(
                (routes[peer], by_id[peer]["record"], source, target))

        for edge in outgoing:
            add_edge("Outgoing", edge["type"], identity, edge["target"], edge["target"])
        for edge in incoming:
            source = edge["source"]
            kind = by_id[source]["record"]["relationships"][edge["edge_index"]]["type"]
            add_edge("Incoming", kind, source, identity, source)
        groups = []
        anchors = set()
        for (direction, kind, label), links in sorted(related_groups.items()):
            base = f"relationships-{direction.lower()}-{kind}"
            anchor = base if base not in anchors else f"{base}-other"
            anchors.add(anchor)
            groups.append((anchor, label, direction, kind, links))
        diagnostic_links = [
            (("diagnostics/index.html" if ordinal < size else f"diagnostics/p/{ordinal // size + 1}.html")
             + f"#diagnostic-{ordinal}", diagnostic, SEVERITY_ICONS.get(diagnostic["severity"], "info"))
            for ordinal, diagnostic in selected.get(identity, ())
        ]

        provenance = dict(location)
        source = sources[location["source"]]
        def link_template(name):
            if federation:
                return source_options.get(source["key"], {}).get(name)
            return semantic["options"][f"source_links.{name}"]["value"]

        source_urls = []
        for name, label in (("file_url", "Committed source file"), ("revision_url", "Committed revision")):
            template = link_template(name)
            if template and source["commit"]:
                url = source_link(template, source=source["key"], revision=source["commit"], path=location["path"] if name == "file_url" else None)
                source_urls.append((url, label))
        if source["workspace"] == "dirty":
            provenance["notice"] = "The committed source may differ from the working tree."
        used_media = {}
        body = render_markdown(record.get("body", ""),
                               resolve_link=link_resolver(source["key"], location["path"], path),
                               resolve_image=image_resolver(source["key"], location["path"], used_media))
        declared = []
        for row in references_by_item.get(identity, ()):
            key = row["source"], row["path"]
            available = key in document_files
            heading = section(key, row["fragment"]) if available and row["fragment"] is not None else None
            declared.append({
                "reference": row["reference"], "state": row["state"],
                "reason": (row["reason"] or "").replace("_", " "),
                "route": document_routes[key] + (f"#{heading.anchor}" if heading else "") if available else None,
                "title": document_titles.get(key),
                "section": (heading.title or heading.slug) if heading else None,
            })
        authored_urls = []
        evidence = record.get("evidence")
        if isinstance(evidence, str) and safe_external_url(evidence):
            authored_urls.append((evidence, "Authored evidence"))
        milestone_applicable = record["type"] in ("requirement", "test_case")
        availability = {
            "Description": "Present" if "description" in record else "Absent",
            "Milestone": ("Present" if "milestone" in record else "Absent") if milestone_applicable
            else "Inapplicable",
            "Markdown": "Present" if "body" in record else "Absent",
            "Tags": "Present" if "tags" in record else "Absent",
            "Execution outcome": ("Present" if "outcome" in record else "Absent")
            if record["type"] == "test_execution" else "Inapplicable",
            "Policy evaluation": "Available" if (
                source["policy_results"] is not None if federation else semantic["results"] is not None
            ) else "Unavailable",
        }
        implementation_refs = []
        template = link_template("file_url")
        for authored_ref in record.get("implementation_refs", ()):
            url = None
            if template and source["commit"]:
                try:
                    url = source_link(template, source=source["key"], revision=source["commit"],
                                      path=authored_ref["path"])
                except ValueError:
                    pass
            implementation_refs.append({**authored_ref, "url": url})
        selection = urlencode({"root": identity})
        primary = {key: value for key, value in record.items()
                   if key not in {"id", "title", "type", "status", "description", "body", "tags", "milestone",
                                  "relationships", "implementation_refs", "documents"}}
        detail = {
            "primary": primary, "groups": groups, "body": body, "normalized": _json(record),
            "milestone": record.get("milestone", "Absent") if milestone_applicable else None,
            "coverage": coverage_by_id.get(identity), "coverage_policy": coverage_policy.get(identity),
            "implementation_refs": implementation_refs,
            "traceability": ("traceability/index.html?" + urlencode({"id": identity})
                             if record["type"] not in {"test_execution", "release"} else None),
            "explore": f"graph/index.html?{selection}",
            "decomposition": f"decomposition/index.html?{selection}" if record["type"] == "requirement" else None,
            "diagnostics": diagnostic_links,
            "diagnostic_selection": "diagnostics/index.html?" + urlencode({"f.Artifact": identity}),
            "diagnostics_complete": semantic["facts"]["validation"]["restitution"]["diagnostics_complete"],
            "location": {**provenance, "revision": source["commit"], "workspace": source["workspace"]},
            "availability": availability, "media": list(used_media.values()),
            "external": external.get(identity, ()),
            "documents": declared if "documents" in record else None,
        }
        page(path, record["title"], record=record, source_urls=source_urls,
             authored_urls=authored_urls, detail=detail)
