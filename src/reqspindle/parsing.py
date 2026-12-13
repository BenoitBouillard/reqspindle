"""Normalize the approved YAML and Markdown input profiles."""

import math
import re

import yaml
from yaml.events import DocumentStartEvent, MappingStartEvent, MappingEndEvent
from yaml.events import SequenceStartEvent, SequenceEndEvent
from yaml.nodes import MappingNode, ScalarNode, SequenceNode

from .report import Problem

NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
NONFINITE = re.compile(r"[+-]?\.(?:inf|nan)", re.IGNORECASE)
MAX_DEPTH = 50


def scalar(node):
    value = node.value
    if node.style is not None:
        return value
    if not value or NONFINITE.fullmatch(value):
        raise Problem("YAML_INVALID")
    if value == "null":
        return None
    if value in ("true", "false"):
        return value == "true"
    if NUMBER.fullmatch(value):
        if "." not in value and "e" not in value.lower():
            if len(value.lstrip("-")) > 1000:
                raise Problem("YAML_INVALID")
            return int(value)
        result = float(value)
        if not math.isfinite(result):
            raise Problem("YAML_INVALID")
        return result
    return value


def convert(node):
    if isinstance(node, ScalarNode):
        result = scalar(node)
        if isinstance(result, str):
            # YAML escapes can spell surrogate code points, which cannot be emitted as UTF-8.
            result.encode("utf-8", errors="strict")
        return result
    if isinstance(node, SequenceNode):
        return [convert(child) for child in node.value]
    if isinstance(node, MappingNode):
        result = {}
        for key_node, value_node in node.value:
            if not isinstance(key_node, ScalarNode):
                raise Problem("YAML_INVALID")
            key = convert(key_node)
            if not isinstance(key, str) or key == "<<" or key in result:
                raise Problem("YAML_INVALID")
            result[key] = convert(value_node)
        return result
    raise Problem("YAML_INVALID")


def yaml_data(text, *, event_limit=None, charge_event=None):
    depth = documents = event_count = 0
    try:
        for event in yaml.parse(text, Loader=yaml.BaseLoader):
            if event_limit is not None:
                event_count += 1
                if event_count > event_limit:
                    raise Problem("INPUT_EVENT_LIMIT")
            if charge_event is not None:
                charge_event()
            if getattr(event, "anchor", None) is not None or getattr(event, "tag", None) is not None:
                raise Problem("YAML_INVALID")
            if isinstance(event, DocumentStartEvent):
                documents += 1
                if documents > 1:
                    raise Problem("YAML_INVALID")
            if isinstance(event, (MappingStartEvent, SequenceStartEvent)):
                depth += 1
                if depth > MAX_DEPTH:
                    raise Problem("INPUT_DEPTH_LIMIT")
            elif isinstance(event, (MappingEndEvent, SequenceEndEvent)):
                depth -= 1
        return convert(yaml.compose(text, Loader=yaml.BaseLoader))
    except (yaml.YAMLError, UnicodeError) as exc:
        raise Problem("YAML_INVALID") from exc


def parse(raw, markdown=False, *, event_limit=None, charge_event=None):
    try:
        text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeError as exc:
        raise Problem("INPUT_ENCODING_INVALID") from exc
    if text.startswith("\ufeff"):
        raise Problem("INPUT_ENCODING_INVALID")
    if not markdown:
        return yaml_data(text, event_limit=event_limit, charge_event=charge_event)
    lines = text.split("\n")
    if lines[0] != "---":
        raise Problem("MARKDOWN_INVALID")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise Problem("MARKDOWN_INVALID") from exc
    data = yaml_data("\n".join(lines[1:end]), event_limit=event_limit, charge_event=charge_event)
    records = data.get("artifacts") if isinstance(data, dict) else None
    if not isinstance(records, list) or len(records) != 1:
        raise Problem("MARKDOWN_INVALID")
    if not isinstance(records[0], dict) or "body" in records[0]:
        raise Problem("MARKDOWN_INVALID")
    records[0]["body"] = "\n".join(lines[end + 1:])
    return data
