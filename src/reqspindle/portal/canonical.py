"""Strict, immutable JSON values and released-compatible canonical bytes."""

import json
import math
from collections.abc import Mapping
from types import MappingProxyType
from typing import TypeAlias

from ..report import render_json

Scalar: TypeAlias = str | int | float | bool | None
Value: TypeAlias = Scalar | tuple["Value", ...] | Mapping[str, "Value"]


def _scalar(value: Scalar) -> Scalar:
    if isinstance(value, str):
        value.encode("utf-8", errors="strict")
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Nonfinite JSON number")
    return value


def freeze(value: object) -> Value:
    """Copy JSON data into owned, recursively immutable containers."""
    if isinstance(value, Mapping):
        result = {}
        for key, child in value.items():
            if not isinstance(key, str):
                raise TypeError("JSON object keys must be strings")
            _scalar(key)
            result[key] = freeze(child)
        return MappingProxyType(result)
    if isinstance(value, (list, tuple)):
        return tuple(freeze(child) for child in value)
    if value is None or isinstance(value, (str, int, float, bool)):
        return _scalar(value)
    raise TypeError("Expected a JSON value")


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON member")
    return result


def _reject_constant(token: str) -> None:
    raise ValueError(f"Invalid JSON constant: {token}")


def read_json(raw: bytes) -> Value:
    """Decode one UTF-8 JSON value with exact integer and floating kinds."""
    return freeze(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs,
                             parse_constant=_reject_constant))


def json_value(value: Value) -> object:
    """Return ordinary JSON containers for a schema validator or encoder."""
    if isinstance(value, Mapping):
        return {key: json_value(child) for key, child in value.items()}
    if isinstance(value, tuple):
        return [json_value(child) for child in value]
    return value


def canonical_json(value: Value) -> bytes:
    """Serialize a frozen value using the existing M2 number and string encoding."""
    return render_json(json_value(value))
