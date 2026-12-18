"""Derive the owned paths of a released portal independently of its manifest."""

from collections import Counter
from importlib.metadata import version
from pathlib import PurePosixPath

from ..schema import TYPES
from .identity import (GENERATION_FILE, HISTORICAL_DOMAIN, route_for_artifact,
                       route_for_document)
from .media import resource_route


def expected_paths(proof, projection):
    facts = proof["input"]
    generator = facts["generator_version"]
    # Released layout changes can occur without a proof schema change.
    if generator not in {
        "0.3.0", "0.3.1", "0.3.2", "0.4.0", "0.5.0", "0.5.1",
        "0.5.2", "0.5.3", "0.5.4", "0.5.5", "0.5.6", version("reqspindle"),
    }:
        raise ValueError("Unrecognized portal generator layout")
    paths = {GENERATION_FILE, "index.html", *projection}
    scripts = 2 if generator in {"0.3.1", "0.3.2", "0.4.0", "0.5.0"} else 3
    bundle = Counter({".css": 1, ".js": scripts, ".svg": 1, ".txt": 1})
    if generator == "0.3.0":
        bundle = Counter({".css": 1, ".js": 1})
    elif generator not in {"0.3.1", "0.3.2", "0.4.0", "0.5.0", "0.5.1", "0.5.2", "0.5.3"}:
        bundle[".js"] = 4
    for asset in facts["assets"]:
        path = asset["path"]
        suffix = PurePosixPath(path).suffix
        expected = "third-party-notices.txt" if suffix == ".txt" else f'assets/{asset["sha256"]}{suffix}'
        if path != expected or bundle[suffix] < 1 or path in paths:
            raise ValueError("Unexpected portal bundle entry")
        bundle[suffix] -= 1
        paths.add(path)
    if any(bundle.values()):
        raise ValueError("Incomplete portal bundle")
    paths.update(resource_route(row) for row in facts["resources"])

    size = facts["options"]["presentation.page_size"]["value"]

    def listing(base, count):
        paths.add(f"{base}/index.html")
        paths.update(f"{base}/p/{number}.html" for number in range(2, (count + size - 1) // size + 1))

    listing("diagnostics", len(facts["diagnostics"]))
    listing("rules", len(facts["catalogue"]))
    listing("waivers", len(facts["waivers"] or ()))
    listing("provenance", 1)
    graph = facts["graph"]
    entries = graph["artifacts"] if graph is not None else ()
    if generator == "0.3.0" and graph is not None:
        counts = Counter(entry["record"]["type"] for entry in entries)
        listing("catalogue", len(entries))
        for kind in TYPES:
            listing(f"catalogue/{kind}", counts[kind])
        listing("graph", len(entries))
        listing("decomposition", sum(not any(
            edge["type"] == "derives_from" for edge in entry["record"].get("relationships", ()))
            for entry in entries))
    else:
        paths.update({"catalogue/index.html", "graph/index.html", "decomposition/index.html"})
        if generator != "0.3.0":
            paths.update(f"catalogue/{kind}/index.html" for kind in TYPES)
    if proof["domain"] != HISTORICAL_DOMAIN:
        paths.add("traceability/index.html")
    federation = facts["facts"].get("federation")
    if federation:
        count = 1 + len(facts["facts"]["provenance"]["sources"]) + len(federation["dependencies"])
        if graph is None:
            count += len(federation["observed_edges"] or ())
        listing("sources", count)
    if generator not in {"0.3.0", "0.3.1", "0.3.2", "0.4.0", "0.5.0", "0.5.1"}:
        paths.update({"documents/index.html", "documents/tree.html", "search/index.html"})
    paths.update(route_for_artifact(entry["record"]["id"]) for entry in entries)
    paths.update(route_for_document(row["source"], row["path"])
                 for row in facts.get("documents", {}).get("files", ()))
    return paths
