"""Produce the initial no-JavaScript status and selected-diagnostic pages."""

from dataclasses import dataclass
from hashlib import sha256
from importlib.resources import files
from posixpath import dirname, relpath

from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape

from ..configuration import identity_key
from ..report import render_json
from ..schema import TYPES
from .data import write_portal_data
from .identity import GENERATION_FILE, generation_proof, route_for_artifact
from .inventory import InventoryEntry, StageSink
from .render import Media, render_markdown
from .resources import emit_media, logical_media_path

ENVIRONMENT = Environment(
    loader=PackageLoader("reqspindle.portal", "templates"),
    autoescape=select_autoescape(("html",)),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)
NAVIGATION = (
    ("index.html", "Overview"),
    ("catalogue/index.html", "Catalogue"),
    ("diagnostics/index.html", "Diagnostics"),
    ("rules/index.html", "Rules and policies"),
    ("waivers/index.html", "Waivers"),
    ("provenance/index.html", "Provenance"),
    ("graph/index.html", "Relationships"),
    ("decomposition/index.html", "Decomposition"),
    ("workspace/index.html", "Workspace"),
)


@dataclass(frozen=True)
class Row:
    anchor: str
    title: str
    subtitle: str | None = None
    data: str | None = None
    url: str | None = None


def _bytes(name):
    return files("reqspindle.portal").joinpath("templates", name).read_bytes()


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
    return (
        ("Portal mode", semantic["mode"].replace("_", " ")),
        ("Validation outcome", validation["status"]),
        ("Blocking errors", summary["errors"]),
        ("Engineering integrity", validation["integrity"].replace("_", " ")),
        ("Policy compliance", validation["policy_compliance"].replace("_", " ")),
        ("Evaluation", "Complete" if validation["evaluation_complete"] else "Incomplete"),
        ("Diagnostic restitution", f'{counts["exported"]} of {counts["detected"]} available'),
        ("Projection", "Complete" if facts["projection_complete"] else "Incomplete"),
        ("Source", source["key"] if source else "Unavailable"),
        ("Git revision", source["commit"] if source else "Unavailable"),
        ("Source state", provenance["cleanliness"]),
        ("Publication policy", qualification["policy"].replace("_", " ")),
        ("Qualification if activated", "Eligible" if qualification["conditional_eligible"]
         else "Ineligible"),
    )


def _diagnostic_rows(records, routes):
    for ordinal, record in enumerate(records):
        outcome = record.get("outcome") or "No outcome"
        identity = record["artifact_id"] or "No artifact"
        yield Row(f"diagnostic-{ordinal}", record["code"], f'{record["severity"]} · {outcome} · {identity}',
                  _json(record), routes.get(record["artifact_id"]))


def _json(value):
    return render_json(value).decode("utf-8")


def _catalogue_rows(entries, routes):
    return tuple(
        Row(f"artifact-{ordinal}", entry["record"]["id"], entry["record"]["title"],
            url=routes[entry["record"]["id"]])
        for ordinal, entry in enumerate(entries)
    )


def render_status_pages(normalized, sink: StageSink, *, generator_version):
    """Emit portable no-script consultation pages into an owned sink."""
    css = _bytes("status.css")
    css_path = f"assets/{sha256(css).hexdigest()}.css"
    css_entry = sink.write(css_path, css)
    template = _bytes("status.html")
    template_entry = InventoryEntry("status.html", len(template), sha256(template).hexdigest())
    proof, encoded, generation_id = generation_proof(
        normalized, generator_version=generator_version, assets=(css_entry,), templates=(template_entry,),
    )
    media = emit_media(normalized["resources"], sink)
    sink.write(GENERATION_FILE, encoded)
    bootstrap = write_portal_data(proof, generation_id, sink)
    render = ENVIRONMENT.get_template("status.html")
    semantic = proof["input"]
    status = _status(proof)
    theme = semantic["options"]["presentation.theme"]["value"]
    size = semantic["options"]["presentation.page_size"]["value"]
    graph = semantic["graph"]
    entries = graph["artifacts"] if graph is not None else ()
    routes = {entry["record"]["id"]: route_for_artifact(entry["record"]["id"]) for entry in entries}
    if len(set(routes.values())) != len(routes):
        raise ValueError("Artifact route collision")

    def page(path, title, *, unavailable=None, rows=(), first_row=1, pages=(),
             rows_title="Records", sections=(), links=()):
        html = render.render(
            title=title, theme=theme, generation_id=generation_id, css=css_path, navigation=NAVIGATION,
            bootstrap=bootstrap,
            page=path, href=lambda target: relpath(target, dirname(path) or "."), status=status,
            rows=rows, rows_title=rows_title, first_row=first_row, sections=sections, links=links,
            pages=pages, unavailable=unavailable,
        )
        sink.write(path, html.encode("utf-8"))

    def listing(base, title, rows, *, empty, links=()):
        def page_path(number):
            return f"{base}/index.html" if number == 1 else f"{base}/p/{number}.html"

        ceiling = max(1, (len(rows) + size - 1) // size)
        for number in range(1, ceiling + 1):
            start = (number - 1) * size
            neighbours = sorted({1, ceiling, max(1, number - 1), number, min(ceiling, number + 1)})
            pagination = tuple((page_path(neighbour), neighbour) for neighbour in neighbours)
            page(page_path(number), title, rows=rows[start:start + size], first_row=start + 1,
                 pages=pagination if ceiling > 1 else (), unavailable=empty if not rows else None,
                 links=links, rows_title=title)

    page("index.html", semantic["facts"]["provenance"]["project"] or "Project overview")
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
    provenance_rows.extend(
        Row(f"media-{ordinal}", resource["path"], resource.get("provenance") or resource["reason"],
            _json(resource))
        for ordinal, resource in enumerate([*semantic["resources"], *semantic["omissions"]])
    )
    listing("provenance", "Provenance", provenance_rows, empty="Provenance is unavailable.")
    page("workspace/index.html", "Workspace",
         unavailable="Workspace actions require the interactive portal.")

    if graph is None:
        for directory, label in (("catalogue", "Catalogue"), ("graph", "Relationships"),
                                 ("decomposition", "Decomposition")):
            page(f"{directory}/index.html", label, unavailable="Engineering graph is unavailable.")
        return

    type_links = tuple((f"catalogue/{name}/index.html", name.replace("_", " ").capitalize())
                       for name in sorted(TYPES))
    catalogue = _catalogue_rows(entries, routes)
    listing("catalogue", "Catalogue", catalogue, empty="No artifacts.", links=type_links)
    for name in sorted(TYPES):
        rows = _catalogue_rows((entry for entry in entries if entry["record"]["type"] == name), routes)
        listing(f"catalogue/{name}", name.replace("_", " ").capitalize(), rows,
                empty="No artifacts of this type.", links=type_links)
    listing("graph", "Relationships", catalogue, empty="No artifacts.")
    roots = _catalogue_rows((entry for entry in entries if not any(
        edge["type"] == "derives_from" for edge in entry["record"].get("relationships", ())
    )), routes)
    listing("decomposition", "Decomposition", roots, empty="No decomposition roots.")

    by_id = {entry["record"]["id"]: entry for entry in entries}
    selected = {}
    for ordinal, diagnostic in enumerate(semantic["diagnostics"]):
        selected.setdefault(diagnostic["artifact_id"], []).append((ordinal, diagnostic))
    for identity, entry in by_id.items():
        path = routes[identity]
        record = entry["record"]
        location = entry["location"]
        outgoing = record.get("relationships", ())
        incoming = graph["incoming"][identity]
        related = [
            (routes[edge["target"]], f'Outgoing {edge["type"]} · {edge["target"]}')
            for edge in outgoing
        ]
        for edge in incoming:
            source = edge["source"]
            kind = by_id[source]["record"]["relationships"][edge["edge_index"]]["type"]
            related.append((routes[source], f'Incoming {kind} · {source}'))
        diagnostic_links = [
            (("diagnostics/index.html" if ordinal < size else f"diagnostics/p/{ordinal // size + 1}.html")
             + f"#diagnostic-{ordinal}", diagnostic["code"])
            for ordinal, diagnostic in selected.get(identity, ())
        ]

        def image(reference):
            logical = logical_media_path(location["path"], reference)
            route, reason = media.get((location["source"], logical), (None, "RESOURCE_UNAUTHORIZED"))
            return Media(relpath(route, dirname(path)) if route else None, reason)

        body = render_markdown(record.get("body", ""), resolve_link=lambda _: None, resolve_image=image)
        page(path, record["title"], sections=(
            ("overview", "Overview", None, _json({key: record[key] for key in ("id", "type", "status")}), ()),
            ("authored", "Authored content", body, _json({key: value for key, value in record.items()
                                                        if key not in {"body", "relationships"}}), ()),
            ("relationships", "Relationships", None, _json({"outgoing": outgoing, "incoming": incoming}), related),
            ("diagnostics", "Selected diagnostics", None, None, diagnostic_links),
            ("provenance", "Provenance", None, _json(location), ()),
            ("normalized", "Normalized record", None, _json(record), ()),
        ))
