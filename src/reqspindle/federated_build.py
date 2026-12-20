"""Generate verified portals from federation-owned input and resource facts."""

from contextlib import ExitStack
from hashlib import sha256
import os
from pathlib import Path

from . import filesystem as fs
from .build_result import diagnostic
from .configuration import CONFIG_PATH
from .documents import evaluate_federation, normalized as normalized_documents
from .federated_graph import evaluate_graph
from .federation import collect_federation
from .git_source import git_binding, verify_observations
from .portal.canonical import freeze
from .portal.destination import UnsafeDestination
from .portal.identity import document_tier, validate_document_source_order
from .portal.input import validate_documents, validate_graph
from .portal.media import MediaBudget, collect as collect_media, committed_paths
from .portal.options import resolve_member_portal_options
from .portal.output import generate, open_output
from .report import Problem, render_json
from .restitution import validation_report
from .rules import catalogue
from .schema import portal_schema, validator

NORMALIZED = {version: validator(portal_schema(f"normalized-input-{version}"))
              for version in (3, 5, 7, 8, 9)}


def normalized_input(snapshot, report, exit_code, settings, source_options, resources, documents=None):
    local = report["context"] == "federated-source"
    tier = document_tier(documents)
    input_version = (3, 5, 7)[tier]
    if documents is not None and not local:
        document_sources = {row["source"] for row in documents["files"]}
        if len(document_sources) > 1:
            declarations = snapshot.federation.common.document["sources"]
            documents = {**documents, "source_order": [key for key in declarations if key in document_sources]}
            validate_document_source_order(documents)
            input_version = 7 + tier
    graph = (snapshot.federation.observed_graph if local and report["integrity"] == "valid"
             else report["graph"])
    coverage = report["coverage"]
    states = {source["workspace"] for source in report["sources"]}
    cleanliness = "dirty" if "dirty" in states else "clean" if states == {"clean"} else "unknown"
    validation = {key: report[key] for key in (
        "status", "integrity", "policy_compliance", "evaluation_complete", "summary",
    )}
    validation.update(
        exit_code=exit_code,
        graph_available=graph is not None,
        restitution={k: report[k] for k in ("diagnostic_counts", "diagnostics_complete")},
    )
    scope = [
        {"ordinal": ordinal, "record_sha256": sha256(render_json(item)).hexdigest(),
         "fact": {"availability": "unavailable"}}
        for ordinal, item in enumerate(report["diagnostics"])
    ]
    data = {
        "input_version": input_version, "mode": "engineering" if graph is not None else "diagnostic_only",
        "evaluation": validation, "qualified_restitution": True,
        "provenance": {"project": report["project"], "project_id": settings["project_id"]["value"],
                       "sources": report["sources"], "cleanliness": cleanliness},
        "graph": graph, "catalogue": catalogue(federated=True, documents=documents is not None),
        "settings": None, "waivers": None, "results": None, "waiver_usage": None,
        "diagnostics": report["diagnostics"], "diagnostic_scope": scope,
        "coverage": coverage, "coverage_policy": (
            list(snapshot.coverage_policy) if snapshot.coverage_policy is not None else None
        ),
        "portal_options": settings, "resources": resources,
        "traceability_facts": None if snapshot.coverage is None else [
            {"requirement_id": identity, "method_mask": fact.mask,
             "verifies": [{"test_id": test, "eligible": eligible} for test, eligible in fact.tests]}
            for identity, fact in snapshot.coverage.items()
        ],
        "federation": {"source_options": source_options, **{key: report[key] for key in (
            "context", "collection_complete", "dependencies", "edge_states", "observed_edges",
        )}},
    }
    if documents is not None:
        data["documents"] = documents
    NORMALIZED[input_version].validate(data)
    if graph is not None:
        validate_graph(graph)
        if documents is not None:
            validate_documents(documents, graph["artifacts"])
    elif documents is not None:
        raise ValueError("Document facts require an engineering graph")
    return freeze(data)


def owner_options(snapshot, settings):
    local = snapshot.federation.common.context == "federated-source"
    options = {}
    for key, source in snapshot.federation.sources.items():
        if source.config is None or source.outcome == "unavailable":
            continue
        if local:
            applicable = settings
        else:
            applicable = resolve_member_portal_options(source.common)
        options[key] = {
            "file_url": applicable["source_links.file_url"]["value"],
            "revision_url": applicable["source_links.revision_url"]["value"],
            "resources": sorted(applicable["resources.include"]["value"]),
            "include": sorted(source.config.source["include"]),
        }
    return options


def protection(root, common, bindings, sources):
    declarations = common.document["sources"] if common.context == "federated-project" else {}

    def check(path, plan):
        canonical = Path(os.path.abspath(path))
        destination_identities = {item.identity() for item in plan.ancestors}
        if canonical.is_relative_to(root.path / CONFIG_PATH):
            raise UnsafeDestination("Destination overlaps the selected configuration")
        for key, declaration in declarations.items():
            literal = root.path / declaration
            normalized = Path(os.path.abspath(literal))
            if canonical.is_relative_to(normalized) or normalized.is_relative_to(canonical):
                raise UnsafeDestination("Destination overlaps a declared source")
            try:
                with ExitStack() as stack:
                    admitted, ancestors, _ = fs.walk_directory(literal, stack)
                    if admitted.identity() in destination_identities:
                        raise UnsafeDestination("Destination aliases a declared source")
                    try:
                        identity = fs.file_identity(canonical.stat(follow_symlinks=False))
                    except FileNotFoundError:
                        identity = None
                    if identity in ancestors:
                        raise UnsafeDestination("Destination is an ancestor of a declared source")
            except FileNotFoundError:
                if key in bindings:
                    raise UnsafeDestination("Declared source disappeared")
            except (OSError, Problem) as exc:
                raise UnsafeDestination("Declared source boundary cannot be established") from exc
        for binding in bindings.values():
            binding.check()
        if declarations:
            for key, binding in bindings.items():
                source = sources[key]
                if source.worktree_binding is not None:
                    verify_observations(binding.root, source.worktree_binding)
                    if git_binding(binding.root) != source.metadata_binding:
                        raise UnsafeDestination("Source Git state changed")
            raw = fs.read_input(root, CONFIG_PATH, fs.FILE_LIMIT)
            if sha256(raw).hexdigest() != common.digest:
                raise UnsafeDestination("Federation configuration changed")

    return check


def build_federation(request, state, root, run, common, settings, stack):
    state.update(context=common.context, config_digest=common.digest)
    try:
        bindings = collect_federation(root, common, run, stack)
        evaluate_graph(run)
        evaluate_federation(run, bindings)
    except Problem as exc:
        run.add(str(exc), {"source": None, "path": exc.path or CONFIG_PATH})
        state["validation_exit"], state["report"] = validation_report(run.snapshot())
        return None

    snapshot = run.snapshot()
    code, report = validation_report(snapshot)
    state.update(validation_exit=code, report=report)
    try:
        options = owner_options(snapshot, settings)
    except Problem:
        state["portal"].append(diagnostic("PORTAL_CONFIG_INVALID"))
        return None

    local = common.context == "federated-source"
    if local and code == 2:
        return None
    engineering = next(iter(snapshot.federation.sources.values())).config if local else None
    inputs = set(settings["resources.include"]["value"]) if local else set()
    if local and snapshot.documents is not None:
        inputs.update(row["path"] for row in snapshot.documents.references if row["path"] is not None)
    source_roots = [Path(os.path.abspath(root.path / path))
                    for path in common.document["sources"].values()] if not local else []
    try:
        output = stack.enter_context(open_output(
            root, engineering, settings["output_dir"]["value"],
            protect=protection(root, common, bindings, snapshot.federation.sources),
            protected_inputs=inputs, source_roots=source_roots,
        ))
    except (OSError, ValueError, Problem):
        state["portal"].append(diagnostic("OUTPUT_DESTINATION_REJECTED"))
        return None

    state["generation_started"] = True
    graph = snapshot.federation.observed_graph if local and snapshot.integrity == "valid" else snapshot.graph
    rows = {}
    if graph is not None:
        for entry in graph["artifacts"]:
            rows.setdefault(entry["location"]["source"], []).append(entry)
    budget = MediaBudget()
    media, resources = {}, []
    facts = snapshot.documents if graph is not None else None
    committed = set()
    try:
        for source in report["sources"]:
            key = source["key"]
            files = [item for (owner, _), item in sorted((facts.files if facts else {}).items())
                     if owner == key]
            # A source may contribute only configuration-selected documents (M3.5).
            if key not in options or (key not in rows and not files):
                continue
            binding = bindings[key]
            binding.check()
            rendered, inventory = collect_media(
                binding.root, {"graph": {"artifacts": rows.get(key, [])}, "sources": [source]},
                options[key]["resources"], budget=budget,
                documents=[(item.path, item.text) for item in files],
            )
            if source["commit"] is not None:
                committed.update((key, path) for path in committed_paths(
                    binding.root, source["commit"], {item.path: item.text.encode("utf-8") for item in files}))
            binding.check()
            media.update({(key, path): item for path, item in rendered.items()})
            resources.extend(inventory)
        documents = None if facts is None else normalized_documents(facts, committed)
        normalized = normalized_input(snapshot, report, code, settings, options, resources, documents)
        return generate(output, normalized, media=media)
    except (OSError, ValueError, Problem):
        state["portal"].append(diagnostic("GENERATION_FAILED"))
        return None
