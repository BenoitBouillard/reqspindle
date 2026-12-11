"""Validate portal configuration before applying any CLI precedence."""

from dataclasses import dataclass
import re
from urllib.parse import quote, urlsplit

from ..configuration import CommonConfiguration, V03
from ..filesystem import patterns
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
    if not isinstance(authored, dict) or set(authored) - {"output_dir", "publication", "source_links"}:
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
        if not PORTAL_OPTIONS.is_valid(candidate):
            raise Problem("PORTAL_CONFIG_INVALID")
    try:
        # Draft 2020-12 considers 50.0 an integer, while authored scalar kinds
        # are significant in the portal's configuration contract.
        if any(type(value) is not int for name, value in authored.get("presentation", {}).items()
               if name != "theme"):
            raise ValueError("Invalid presentation option")
        links = authored.get("source_links", {})
        for key, template in links.items():
            source_link(template, source="source", revision="a" * 40,
                        path="docs/file.md" if key == "file_url" else None)
        patterns(authored.get("resources", {}).get("include", ()))
    except (Problem, UnicodeError, ValueError) as exc:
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
