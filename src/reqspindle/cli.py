"""Public command line for local validation and configuration discovery."""

import argparse
from functools import partial
from importlib.metadata import version
import os
from pathlib import Path
import re
import sys

from .report import InstalledSchemaError, render_json
from .transport import deliver


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"{option_string} may only be specified once")
        setattr(namespace, self.dest, values)


class OnceFlag(Once):
    def __init__(self, option_strings, dest, const, **kwargs):
        super().__init__(option_strings, dest, nargs=0, const=const, **kwargs)

    def __call__(self, parser, namespace, values, option_string=None):
        super().__call__(parser, namespace, self.const, option_string)


def raw_stdout(data):
    descriptor = sys.stdout.fileno()
    if os.name == "nt":
        import msvcrt
        msvcrt.setmode(descriptor, os.O_BINARY)
    return os.write(descriptor, data)


def port_number(value):
    try:
        port = int(value)
    except ValueError:
        port = 0
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be an integer from 1 to 65535")
    return port


def deliver_onboarding(operation):
    lines = []

    def build():
        return operation(emit=lines.append), "".join(line + "\n" for line in lines)

    def delivery_failed():
        print("Could not deliver the operation summary to stdout.", file=sys.stderr, flush=True)
        for line in lines:
            print(line, file=sys.stderr, flush=True)

    return deliver(build, None, lambda summary: summary.encode("utf-8"), raw_stdout,
                   on_failure=delivery_failed)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reqspindle", allow_abbrev=False)
    parser.add_argument("--version", action=OnceFlag, const=True, help="show the installed version")
    commands = parser.add_subparsers(dest="command")
    for name in ("validate", "rules", "policies"):
        command = commands.add_parser(name, allow_abbrev=False)
        if name != "rules":
            command.add_argument("--project", action=Once, type=Path)
            command.add_argument("--source", action="append")
        command.add_argument("--format", action=Once, choices=("text", "json"))
        if name == "validate":
            command.add_argument("--verbose", action=OnceFlag, const=True,
                                 help="show detailed policy settings and results")
    trace = commands.add_parser("traceability", allow_abbrev=False)
    trace.add_argument("--project", action=Once, type=Path)
    trace.add_argument("--matrix", action=Once,
                       choices=("requirement-to-test", "requirement-to-allocation", "source-verification"))
    trace.add_argument("--source", action="append")
    trace.add_argument("--format", action=Once, choices=("text", "csv", "json"))
    trace.add_argument("--id", action=Once)
    trace.add_argument("--include-descendants", action=OnceFlag, const=True)
    trace.add_argument("--coverage", action=OnceFlag, const=True)
    for facet in ("namespace", "milestone", "tag", "allocated-to", "addresses"):
        trace.add_argument(f"--{facet}", action="append")
    portal = commands.add_parser("build", allow_abbrev=False,
                                 help="generate or safely replace a static portal")
    portal.add_argument("--project", action=Once, type=Path)
    portal.add_argument("--output-dir", action=Once,
                        help="safe output path (default: build/portal or project setting)")
    portal.add_argument("--format", action=Once, choices=("text", "json"))
    portal.add_argument("--publication-policy", action=Once,
                        choices=("validated", "integrity_valid", "diagnostic_allowed"))
    cleanliness = portal.add_mutually_exclusive_group()
    cleanliness.add_argument("--require-clean", action=OnceFlag, dest="require_clean", const=True)
    cleanliness.add_argument("--allow-dirty", action=OnceFlag, dest="require_clean", const=False)
    portal.add_argument("--require-publishable", action=OnceFlag, const=True)
    preview = commands.add_parser("serve", allow_abbrev=False,
                                  help="generate and refresh a local portal on loopback")
    preview.add_argument("--project", action=Once, type=Path, help="project root (default: current directory)")
    preview.add_argument("--port", action=Once, type=port_number, help="HTTP port (default: 8000)")
    candidate = commands.add_parser("next-id", allow_abbrev=False)
    candidate.add_argument("--project", action=Once, type=Path)
    candidate.add_argument("--type", action=Once, required=True)
    candidate.add_argument("--namespace", action=Once)
    candidate.add_argument("--format", action=Once, choices=("text", "json"))
    init = commands.add_parser("init", allow_abbrev=False)
    init.add_argument("--project", action=Once, type=Path)
    init.add_argument("--name", action=Once, required=True)
    init.add_argument("--namespace", action=Once, required=True)
    init.add_argument("--artifacts-dir", action=Once)
    guides = commands.add_parser("docs", allow_abbrev=False)
    guides.add_argument("--output-dir", action=Once, type=Path)
    mode = guides.add_mutually_exclusive_group()
    mode.add_argument("--check", action=OnceFlag, const=True)
    mode.add_argument("--update", action=OnceFlag, const=True)
    guides.add_argument("--force", action=OnceFlag, const=True,
                        help="replace modified guides during update, permanently losing local edits")
    options = parser.parse_args(argv)
    if options.version:
        if options.command:
            parser.error("--version must be used alone")
        return deliver(lambda: (0, version("reqspindle")), None,
                       lambda value: (value + "\n").encode("utf-8"), raw_stdout)
    if not options.command:
        parser.error("a command or --version is required")
    if options.command == "validate" and options.verbose and options.format == "json":
        parser.error("--verbose is only available for text output")

    try:
        return dispatch(options, parser, trace)
    except InstalledSchemaError:
        print("Installed engineering schemas are unavailable.", file=sys.stderr, flush=True)
        return 2


def dispatch(options, parser, trace):
    sources = getattr(options, "source", None) or ()
    if any(not re.fullmatch(r"[a-z][a-z0-9-]*", source) for source in sources):
        parser.error("Select canonical --source keys.")
    if options.command == "traceability":
        from .traceability import cli_scope, command

        try:
            scope = cli_scope(options)
        except ValueError as exc:
            trace.error(str(exc))
        return command(options, scope, raw_stdout,
                       lambda message: print(message, file=sys.stderr, flush=True))

    if options.command == "docs":
        if options.force and not options.update:
            parser.error("--force requires --update")
        from .onboarding import GUIDE_PATH, docs

        return deliver_onboarding(partial(
            docs, options.output_dir or Path(*GUIDE_PATH),
            check=options.check, update=options.update, force=options.force,
        ))

    if options.command == "init":
        from .onboarding import initialize

        return deliver_onboarding(partial(
            initialize, options.project or Path("."), options.name, options.namespace,
            options.artifacts_dir,
        ))

    if options.command == "next-id":
        from .next_id import command

        return command(options.project or Path("."), options.type, options.namespace,
                       options.format, raw_stdout)

    if options.command == "build":
        from .build import BuildRequest, build_project
        from .build_result import encode_result, render_text
        from .portal.options import PortalOverrides

        request = BuildRequest(options.project or Path("."),
                               PortalOverrides(options.output_dir, options.publication_policy,
                                               options.require_clean), bool(options.require_publishable))
        return build_project(request, raw_stdout,
                             encode=encode_result if options.format == "json" else render_text,
                             notify=lambda message: print(message, file=sys.stderr, flush=True))

    if options.command == "serve":
        from .preview import serve

        return serve(options.project or Path("."), options.port or 8000)

    from .evaluation import Evaluation
    from .engine import SourceSelectionError
    from .federated_report import encode as versioned_json
    from .restitution import discovery_report, render_m2_text, validation_report

    def encode_json(payload):
        if ("context" in payload or payload.get("rules_version") == "0.3"
                or payload.get("report_version") in ("0.5", "0.7")):
            return versioned_json(payload)
        return render_json(payload)

    encode = encode_json if options.format == "json" else render_m2_text
    if options.command == "validate":
        if options.verbose:
            encode = partial(render_m2_text, verbose=True)
        from .engine import validate_project

        try:
            project = options.project or Path(".")
            snapshot, cleanup_failed = validate_project(project, sources) if sources else validate_project(project)
        except SourceSelectionError as exc:
            parser.error(str(exc))
        selection = {"selected": sources} if sources else {}
        build = partial(validation_report, snapshot, recovery=cleanup_failed, **selection)
        recover = partial(validation_report, snapshot, recovery=True, **selection)
        if cleanup_failed:
            return deliver(build, None, encode, raw_stdout)
    elif options.command == "policies":
        from .engine import inspect_policies

        try:
            project = options.project or Path(".")
            snapshot = inspect_policies(project, sources) if sources else inspect_policies(project)
        except SourceSelectionError as exc:
            parser.error(str(exc))
        build = partial(discovery_report, "policies", snapshot, selected=sources)
        recover = partial(discovery_report, "policies", snapshot, recovery=True, selected=sources)
    else:
        from .rules import catalogue

        snapshot = Evaluation().snapshot()
        build = lambda: discovery_report("rules", snapshot, catalogue(federated=True), installed=True)
        recover = partial(discovery_report, "rules", snapshot, recovery=True, installed=True)
    return deliver(build, recover, encode, raw_stdout)
