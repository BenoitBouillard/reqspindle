"""Single-run offline engineering portal orchestration."""

from contextlib import ExitStack
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from .build_result import diagnostic, make_result
from .configuration import CONFIG_PATH, read_common, resolve_engineering
from .engine import authorize, evaluate_resolved
from .evaluation import Evaluation
from .portal.identity import document_tier
from .portal.input import freeze_input
from .documents import normalized as normalized_documents
from .portal.media import collect, committed_paths
from .portal.options import PortalOverrides, resolve_portal_options
from .portal.destination import UnsafeDestination
from .portal.output import RecoveryRequired, generate, open_output
from .report import Problem, location, render_json
from .restitution import qualify_portal, validation_report
from .rules import catalogue
from .transport import deliver


@dataclass(frozen=True)
class BuildRequest:
    project: Path
    overrides: PortalOverrides = PortalOverrides()
    gate_requested: bool = False
    configuration_binding: tuple | None = None


def _configuration(run, root):
    where = location(None, CONFIG_PATH)
    try:
        return read_common(root)
    except FileNotFoundError:
        run.add("CONFIG_MISSING", where)
    except OSError:
        run.add("INPUT_UNREADABLE", where)
    except Problem as exc:
        run.add(str(exc), where)
    return None


def _handoff(report, code, scope, usage, settings, resources, coverage, documents=None):
    sources = report["sources"]
    validation = {key: report[key] for key in (
        "status", "integrity", "policy_compliance", "evaluation_complete", "summary",
    )}
    validation.update(exit_code=code, graph_available=report["graph"] is not None,
                      restitution={key: report[key] for key in ("diagnostic_counts", "diagnostics_complete")})
    data = {
        "input_version": (2, 4, 6)[document_tier(documents)], "mode": "engineering" if report["graph"] is not None else "diagnostic_only",
        "evaluation": validation, "qualified_restitution": True,
        "provenance": {"project": report["project"], "project_id": None, "sources": sources,
                       "cleanliness": sources[0]["workspace"] if sources else "unknown"},
        "graph": report["graph"], "catalogue": catalogue(documents=documents is not None),
        "settings": report["effective_policies"],
        "waivers": report["waivers"], "results": report["policy_results"],
        "diagnostics": report["diagnostics"], "diagnostic_scope": scope, "waiver_usage": usage,
        "portal_options": settings, "resources": list(resources),
        "coverage": report["coverage"], "coverage_policy": report["coverage_policy"],
        "traceability_facts": None if coverage is None else [
            {"requirement_id": identity, "method_mask": fact.mask,
             "verifies": [{"test_id": test, "eligible": eligible} for test, eligible in fact.tests]}
            for identity, fact in coverage.items()
        ],
    }
    if documents is not None:
        data["documents"] = documents
    return freeze_input(data)


def _build(request, state):
    generation = None
    run = Evaluation(capture_portal=True)
    with ExitStack() as stack:
        root = authorize(request.project, stack, run)
        common = _configuration(run, root) if root is not None else None
        if common is None:
            state["validation_exit"], state["report"] = validation_report(run.snapshot())
            return
        if (request.configuration_binding is not None
                and common.file_binding != request.configuration_binding):
            run.add("INPUT_UNREADABLE", location(None, CONFIG_PATH))
            state["validation_exit"], state["report"] = validation_report(run.snapshot())
            return
        if common.context != "standalone":
            state.update(context=common.context, config_digest=common.digest)
        try:
            settings = resolve_portal_options(common, request.overrides)
        except Problem:
            state["portal"].append(diagnostic("PORTAL_CONFIG_INVALID"))
            return
        state["settings"] = settings
        if common.context != "standalone":
            from .federated_build import build_federation

            generation = build_federation(request, state, root, run, common, settings, stack)
        else:
            generation = _build_standalone(root, common, settings, run, state, stack)
    state["generation"] = generation


def _build_standalone(root, common, settings, run, state, stack):
    try:
        engineering = resolve_engineering(common)
    except Problem as exc:
        run.add(str(exc), location(None, CONFIG_PATH))
        state["validation_exit"], state["report"] = validation_report(run.snapshot())
        return

    snapshot = evaluate_resolved(root, engineering, run)
    try:
        code, report, scope, usage = qualify_portal(snapshot)
    except Exception:
        state["validation_exit"], state["report"] = validation_report(snapshot, recovery=True)
        return
    state.update(validation_exit=code, report=report)
    if code == 2:
        return

    facts = snapshot.documents
    inputs = set(settings["resources.include"]["value"])
    if facts is not None:
        inputs.update(row["path"] for row in facts.references if row["path"] is not None)
    try:
        output = stack.enter_context(open_output(root, engineering, settings["output_dir"]["value"],
                                                 protected_inputs=inputs))
    except (ValueError, OSError, Problem):
        state["portal"].append(diagnostic("OUTPUT_DESTINATION_REJECTED"))
        return
    state["generation_started"] = True
    try:
        files = () if facts is None else tuple(facts.files.values())
        media, resources = collect(root, report, settings["resources.include"]["value"],
                                   documents=[(item.path, item.text) for item in files])
        documents = None
        if facts is not None:
            source = report["sources"][0]
            matched = committed_paths(root, source["commit"],
                                      {item.path: item.text.encode("utf-8") for item in files})
            documents = normalized_documents(facts, {(source["key"], path) for path in matched})
        normalized = _handoff(report, code, scope, usage, settings, resources, snapshot.coverage, documents)
        if media:
            return generate(output, normalized, media=media)
        return generate(output, normalized)
    except Exception:
        state["portal"].append(diagnostic("GENERATION_FAILED"))
        return


def build_project(request: BuildRequest, write, *, encode=render_json, notify=None):
    """Run evaluation and rendering once, then deliver a bounded result."""
    state = {"settings": None, "report": None, "validation_exit": None, "generation": None,
             "generation_started": False, "gate_requested": request.gate_requested, "portal": []}
    try:
        _build(request, state)
    except RecoveryRequired as exc:
        if notify is not None:
            notify(str(exc))
        state["portal"].append(diagnostic("GENERATION_FAILED"))
    except (OSError, UnsafeDestination, Problem):
        state["portal"].append(diagnostic("GENERATION_FAILED"))
    except Exception:
        state["portal"].append(diagnostic("INTERNAL_BUILD_FAILURE"))
    return deliver(partial(make_result, **state), partial(make_result, **state, recovery=True), encode, write)
