"""Validate portal configuration before applying any CLI precedence."""

from dataclasses import dataclass, replace
import re
from urllib.parse import quote, urlsplit

from ..configuration import CommonConfiguration, V03
from ..report import Problem
from ..schema import uri, validator

PORTAL_OPTIONS = validator({"$ref": V03["$id"] + "#/properties/portal"})
PUBLICATION_POLICIES = ("validated", "integrity_valid", "diagnostic_allowed")
DEFAULTS = {
    "project_id": None,
    "output_dir": "build/portal",
    "publication.policy": "validated",
    "publication.require_clean": True,
    "presentation.theme": "system",
    "presentation.page_size": 50,
    "presentation.graph_nodes": 200,
    "presentation.graph_edges": 500,
    "source_links.file_url": None,
    "source_links.revision_url": None,
    "resources.include": (),
}
PLACEHOLDER = re.compile(r"\{([a-z]+)\}")
ENCODED_CONTROL = re.compile(r"%(?:[01][0-9a-f]|7f|5c)", re.IGNORECASE)


@dataclass(frozen=True)
class PortalOverrides:
    output_dir: str | None = None
    policy: str | None = None
    require_clean: bool | None = None


def source_link(template, *, source, revision, path=None):
    """Substitute encoded logical components into a checked absolute URL."""
    allowed = {"source", "revision"} if path is None else {"source", "revision", "path"}
    required = allowed - {"source"}
    names = set(PLACEHOLDER.findall(template))
    if not required <= names <= allowed:
        raise ValueError("Invalid source-link placeholders")
    values = {"source": quote(source, safe=""), "revision": quote(revision, safe="")}
    if path is not None:
        values["path"] = quote(path, safe="/")
    raw_parts = urlsplit(template)
    placements = [raw_parts.path]
    for part in raw_parts.query.split("&"):
        _, separator, value = part.partition("=")
        if separator:
            placements.append(value)
    if sum(len(PLACEHOLDER.findall(part)) for part in placements) != len(
            PLACEHOLDER.findall(template)):
        raise ValueError("Source-link placeholder outside path or query value")

    resolved = PLACEHOLDER.sub(lambda match: values[match[1]], template)
    if (re.search(r"[\\\x00-\x20\x7f]", resolved)
            or ENCODED_CONTROL.search(resolved) or not uri(resolved)):
        raise ValueError("Invalid source-link URI")
    parts = urlsplit(resolved)
    if (parts.scheme not in {"https", "http"} or not parts.hostname or parts.username is not None
            or (raw_parts.scheme, raw_parts.netloc) != (parts.scheme, parts.netloc)):
        raise ValueError("Invalid source-link authority")
    return resolved


def resolve_portal_options(common: CommonConfiguration, overrides: PortalOverrides):
    authored = common.document.get("portal", {})
    if common.context == "federated-project" and {"source_links", "resources"} & authored.keys():
        raise Problem("PORTAL_CONFIG_INVALID")
    cli = {
        key: value for key, value in {
            "output_dir": overrides.output_dir,
            "publication": {key: value for key, value in {
                "policy": overrides.policy, "require_clean": overrides.require_clean,
            }.items() if value is not None},
        }.items() if value is not None
    }
    for candidate in (authored, cli):
        released = candidate
        if common.context != "standalone":
            released = {key: value for key, value in candidate.items()
                        if key not in {"project_id", "presentation"}}
        if not PORTAL_OPTIONS.is_valid(released):
            raise Problem("PORTAL_CONFIG_INVALID")
    if common.context != "standalone":
        # Authored federation presentation uses the value domains already
        # used by the released normalized presentation fields.
        project_id = authored.get("project_id")
        presentation = authored.get("presentation", {})
        if (not isinstance(presentation, dict)
                or set(presentation) - {"theme", "page_size", "graph_nodes", "graph_edges"}
                or "project_id" in authored and (not isinstance(project_id, str)
                    or not re.fullmatch(r"[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}", project_id))):
            raise Problem("PORTAL_CONFIG_INVALID")
        limits = {"page_size": (10, 250), "graph_nodes": (2, 500), "graph_edges": (1, 1500)}
        for key, value in presentation.items():
            if key == "theme":
                valid = value in ("system", "light", "dark")
            else:
                minimum, maximum = limits[key]
                valid = type(value) is int and minimum <= value <= maximum
            if not valid:
                raise Problem("PORTAL_CONFIG_INVALID")
    from .media import allowed_path

    if not all(allowed_path(path) for path in authored.get("resources", {}).get("include", ())):
        raise Problem("PORTAL_CONFIG_INVALID")
    try:
        links = authored.get("source_links", {})
        for key, template in links.items():
            source_link(template, source="source", revision="a" * 40,
                        path="docs/file.md" if key == "file_url" else None)
    except (UnicodeError, ValueError) as exc:
        raise Problem("PORTAL_CONFIG_INVALID") from exc

    settings = {}
    for key, default in DEFAULTS.items():
        group, separator, leaf = key.partition(".")
        project_values = authored.get(group, {}) if separator else authored
        cli_values = cli.get(group, {}) if separator else cli
        name = leaf or group
        if name in cli_values:
            value, origin = cli_values[name], "cli"
        elif name in project_values:
            value, origin = project_values[name], "project"
        else:
            value, origin = default, "built_in"
        settings[key] = {"value": list(value) if key == "resources.include" else value,
                         "origin": origin}
    return settings


def resolve_member_portal_options(common: CommonConfiguration):
    """Resolve the options owned by a source participating in a combined portal."""
    authored = common.document.get("portal", {})
    document = {"portal": {key: authored[key] for key in ("source_links", "resources") if key in authored}}
    return resolve_portal_options(replace(common, document=document), PortalOverrides())
