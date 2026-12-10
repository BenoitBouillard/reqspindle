"""Single-run portal orchestration over the generation and destination interface."""

from contextlib import AbstractContextManager, ExitStack
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Protocol

from .build_result import BuildFacts, DestinationResult, VerifiedStage, diagnostic, make_result
from .configuration import CONFIG_PATH, ResolvedConfiguration, read_common, resolve_engineering
from .engine import authorize, evaluate_resolved
from .evaluation import Evaluation
from .portal.canonical import Value
from .portal.input import freeze_input
from .portal.options import PortalOverrides, resolve_portal_options
from .report import OPERATIONAL, Problem, location, render_json
from .restitution import qualify_portal, validation_report
from .rules import catalogue
from .transport import deliver


@dataclass(frozen=True)
class BuildRequest:
    project: Path
    overrides: PortalOverrides = PortalOverrides()
    gate_requested: bool = False


class AuthorizedPortal(Protocol):
    def collect_resources(self, graph: dict) -> list:
        """Read authorized media before handing input to the generator."""

    def stage(self, normalized: Value) -> VerifiedStage:
        """Generate into the protected stage, then verify the exact bytes."""

    def activate(self, stage: VerifiedStage) -> DestinationResult:
        """Activate, verify and clean up while holding physical exclusion."""


class PortalBackend(Protocol):
    def authorize(self, root, settings: dict, engineering: ResolvedConfiguration | None
                  ) -> AbstractContextManager[AuthorizedPortal]:
        """Classify destination and acquire exclusion before evaluation."""


class DestinationProblem(Exception):
    """A classified failure with established post-operation destination facts."""

    def __init__(self, code: str, result: DestinationResult):
        super().__init__(code)
        self.result = result


def _restitute_terminal(run, facts):
    snapshot = run.snapshot()
    try:
        code, report = validation_report(snapshot)
    except Exception:
        code, report = validation_report(snapshot, recovery=True)
        facts.settle("restitution", "failed")
    else:
        facts.settle("restitution", "completed")
    facts.retain_validation(code, report)


def _configuration(root, run, facts):
    config_location = location(None, CONFIG_PATH)
    if root is None:
        facts.settle("configuration", "failed")
    else:
        try:
            common = read_common(root)
        except FileNotFoundError:
            run.add("CONFIG_MISSING", config_location)
            facts.settle("configuration", "rejected")
        except OSError:
            run.add("INPUT_UNREADABLE", config_location)
            facts.settle("configuration", "failed")
        except Problem as exc:
            code = str(exc)
            run.add(code, config_location)
            facts.settle("configuration", "failed" if code in OPERATIONAL else "rejected")
        else:
            facts.settle("configuration", "completed")
            return common
    facts.failed = True
    _restitute_terminal(run, facts)
    return None


def _build(request, backend, facts, stack):
    run = Evaluation(capture_portal=True)
    root = authorize(request.project, stack, run)
    common = _configuration(root, run, facts)
    if common is None:
        return
    try:
        facts.settings = resolve_portal_options(common, request.overrides)
    except Problem:
        facts.fail("portal_options", "PORTAL_CONFIG_INVALID", "rejected")
        return
    facts.provenance["project_id"] = facts.settings["project_id"]["value"]
    facts.settle("portal_options", "completed")

    try:
        engineering = resolve_engineering(common)
    except Problem as exc:
        engineering = None
        run.add(str(exc), location(None, CONFIG_PATH))
        if str(exc) in OPERATIONAL:
            facts.settle("engineering_configuration", "failed")
            facts.failed = True
            _restitute_terminal(run, facts)
            return
        facts.settle("engineering_configuration", "rejected")
    else:
        facts.settle("engineering_configuration", "completed")

    # Preserve the already-established D52 rejection even if authorization fails.
    if engineering is None:
        code, report, scope, usage = qualify_portal(run.snapshot())
        facts.retain_validation(code, report)
        facts.settle("restitution", "completed")
    try:
        portal = stack.enter_context(backend.authorize(root, facts.settings, engineering))
    except DestinationProblem as exc:
        facts.destination = exc.result
        failure = "rejected" if str(exc) == "OUTPUT_DESTINATION_REJECTED" else "failed"
        facts.fail("destination_authorization", str(exc), failure)
        return
    except Exception:
        facts.destination = DestinationResult("unknown", None)
        facts.fail("destination_authorization", "INTERNAL_BUILD_FAILURE")
        return
    facts.settle("destination_authorization", "completed")

    if engineering is not None:
        snapshot = evaluate_resolved(root, engineering, run)
        facts.settle("evaluation", "failed" if snapshot.operational else "completed")
        try:
            code, report, scope, usage = qualify_portal(snapshot)
        except Exception:
            code, report = validation_report(snapshot, recovery=True)
            facts.retain_validation(code, report)
            facts.fail("restitution", "INTERNAL_BUILD_FAILURE")
            return
        facts.retain_validation(code, report)
        facts.settle("restitution", "completed")
    if code == 2:
        facts.failed = True
        return

    graph = report["graph"]
    mode = "engineering" if graph is not None else "diagnostic_only"
    resources = []
    if graph is not None:
        try:
            resources = portal.collect_resources(graph)
        except Exception:
            facts.fail("resources", "RESOURCE_COLLECTION_FAILED")
            return
        facts.settle("resources", "completed")
    data = {
        "input_version": 1, "mode": mode, "evaluation": facts.validation,
        "qualified_restitution": True, "provenance": facts.provenance,
        "graph": graph, "catalogue": catalogue(), "settings": report["effective_policies"],
        "waivers": report["waivers"], "results": report["policy_results"],
        "diagnostics": facts.engineering, "diagnostic_scope": scope, "waiver_usage": usage,
        "portal_options": facts.settings, "resources": resources,
    }
    try:
        normalized = freeze_input(data)
    except Exception:
        facts.fail("staging", "PORTAL_INPUT_INVALID")
        return
    try:
        generation = portal.stage(normalized)
        if generation.mode != mode:
            raise ValueError("Verified stage mode does not match normalized input")
    except Exception:
        facts.fail("staging", "GENERATION_FAILED")
        return
    facts.generation = generation
    facts.settle("staging", "completed")
    try:
        facts.destination = portal.activate(generation)
        if facts.destination != DestinationResult("activated", True):
            raise DestinationProblem("ACTIVATION_FAILED", facts.destination)
    except DestinationProblem as exc:
        facts.destination = exc.result
        facts.fail("activation", str(exc))
    except Exception:
        facts.destination = DestinationResult("unknown", None)
        facts.fail("activation", "ACTIVATION_FAILED")
    else:
        facts.settle("activation", "completed")


def build_project(request: BuildRequest, backend: PortalBackend, write, *, encode=render_json):
    """Run each authorized stage once and deliver the settled result."""
    facts = BuildFacts(request.gate_requested)
    recovery = False
    try:
        with ExitStack() as stack:
            _build(request, backend, facts, stack)
    except Exception:
        if facts.stages["activation"] == "completed":
            recovery = True
        else:
            facts.failed = True
            facts.portal.append(diagnostic("eligibility", "INTERNAL_BUILD_FAILURE"))
    facts.settle("eligibility", "completed")
    normal = partial(make_result, facts, recovery=recovery)
    retry = None if recovery else partial(make_result, facts, recovery=True)
    return deliver(normal, retry, encode, write)
