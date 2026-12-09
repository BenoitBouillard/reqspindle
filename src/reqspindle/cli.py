"""Public command line for local validation and configuration discovery."""

import argparse
from functools import partial
import os
from pathlib import Path
import sys

from .report import render_json
from .transport import deliver


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"{option_string} may only be specified once")
        setattr(namespace, self.dest, values)


def raw_stdout(data):
    descriptor = sys.stdout.fileno()
    if os.name == "nt":
        import msvcrt
        msvcrt.setmode(descriptor, os.O_BINARY)
    return os.write(descriptor, data)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reqspindle", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "rules", "policies"):
        command = commands.add_parser(name, allow_abbrev=False)
        if name != "rules":
            command.add_argument("--project", action=Once, type=Path)
        command.add_argument("--format", action=Once, choices=("text", "json"))
    options = parser.parse_args(argv)

    from .evaluation import Evaluation
    from .restitution import discovery_report, render_m2_text, validation_report

    encode = render_json if options.format == "json" else render_m2_text
    if options.command == "validate":
        from .engine import validate_project

        snapshot, cleanup_failed = validate_project(options.project or Path("."))
        build = partial(validation_report, snapshot, recovery=cleanup_failed)
        recover = partial(validation_report, snapshot, recovery=True)
        if cleanup_failed:
            return deliver(build, None, encode, raw_stdout)
    elif options.command == "policies":
        from .engine import inspect_policies

        snapshot = inspect_policies(options.project or Path("."))
        build = partial(discovery_report, "policies", snapshot)
        recover = partial(discovery_report, "policies", snapshot, recovery=True)
    else:
        from .rules import catalogue

        snapshot = Evaluation().snapshot()
        build = lambda: discovery_report("rules", snapshot, catalogue())
        recover = partial(discovery_report, "rules", snapshot, recovery=True)
    return deliver(build, recover, encode, raw_stdout)
