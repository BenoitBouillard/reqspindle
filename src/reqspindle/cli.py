"""Public command line for local validation."""

import argparse
from pathlib import Path
import sys

from .report import Report, render_json, render_text


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"{option_string} may only be specified once")
        setattr(namespace, self.dest, values)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reqspindle", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", allow_abbrev=False)
    validate.add_argument("--project", action=Once, type=Path)
    validate.add_argument("--format", action=Once, choices=("text", "json"))
    options = parser.parse_args(argv)
    try:
        from .engine import validate_project

        report = validate_project(options.project or Path("."))
    except Exception:
        report = Report()
        report.add("INTERNAL_FAILURE")
    code, payload = report.finish()
    if options.format == "json":
        sys.stdout.buffer.write(render_json(payload))
    else:
        sys.stdout.buffer.write(render_text(payload).encode("utf-8"))
    return code
