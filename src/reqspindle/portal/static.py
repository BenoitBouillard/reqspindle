"""Produce the initial no-JavaScript status and selected-diagnostic pages."""

from dataclasses import dataclass
from hashlib import sha256
from importlib.resources import files
from posixpath import dirname, relpath

from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape

from ..report import render_json
from .identity import GENERATION_FILE, generation_proof
from .inventory import InventoryEntry, StageSink

ENVIRONMENT = Environment(
    loader=PackageLoader("reqspindle.portal", "templates"),
    autoescape=select_autoescape(("html",)),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
)
NAVIGATION = (("index.html", "Overview"), ("diagnostics/index.html", "Diagnostics"))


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


def _diagnostic_rows(records):
    for ordinal, record in enumerate(records):
        outcome = record.get("outcome") or "No outcome"
        identity = record["artifact_id"] or "No artifact"
        yield Row(f"diagnostic-{ordinal}", record["code"], f'{record["severity"]} · {outcome} · {identity}',
                  render_json(record).decode("utf-8"))


def render_status_pages(normalized, sink: StageSink, *, generator_version):
    """Emit the status shell and all selected diagnostics into an owned sink."""
    css = _bytes("status.css")
    css_path = f"assets/{sha256(css).hexdigest()}.css"
    css_entry = sink.write(css_path, css)
    template = _bytes("status.html")
    template_entry = InventoryEntry("status.html", len(template), sha256(template).hexdigest())
    proof, encoded, generation_id = generation_proof(
        normalized, generator_version=generator_version, assets=(css_entry,), templates=(template_entry,),
    )
    sink.write(GENERATION_FILE, encoded)
    render = ENVIRONMENT.get_template("status.html")
    semantic = proof["input"]
    status = _status(proof)
    theme = semantic["options"]["presentation.theme"]["value"]

    def page(path, title, *, unavailable=None, rows=(), first_row=1, pages=()):
        html = render.render(
            title=title, theme=theme, generation_id=generation_id, css=css_path, navigation=NAVIGATION,
            page=path, href=lambda target: relpath(target, dirname(path) or "."), status=status,
            rows=rows, rows_title="Selected diagnostics", first_row=first_row,
            pages=pages, unavailable=unavailable,
        )
        sink.write(path, html.encode("utf-8"))

    page("index.html", semantic["facts"]["provenance"]["project"] or "Project overview")
    diagnostics = tuple(_diagnostic_rows(semantic["diagnostics"]))
    size = semantic["options"]["presentation.page_size"]["value"]
    pagination = tuple(
        ("diagnostics/index.html" if number == 1 else f"diagnostics/p/{number}.html", number)
        for number in range(1, max(1, (len(diagnostics) + size - 1) // size) + 1)
    )
    for path, number in pagination:
        start = (number - 1) * size
        page(path, "Diagnostics", rows=diagnostics[start:start + size], first_row=start + 1,
             pages=pagination if len(pagination) > 1 else (),
             unavailable="No selected diagnostics are available." if not diagnostics else None)
