"""WP01 contract vectors for RSP-TST-062 and RSP-TST-071 (CT-06, DET-02)."""

from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path

from jsonschema import Draft202012Validator
import pytest

from reqspindle.portal.canonical import canonical_json, freeze, read_json
from reqspindle.schema import M4_SCHEMA_NAMES, M5_SCHEMA_NAMES, PORTAL_SCHEMA_NAMES, portal_schema, validator

PLAN = Path(__file__).resolve().parents[2] / "docs" / "planning" / "m3-implementation"


def fixture(name):
    return json.loads((PLAN / "fixtures" / f"{name}.json").read_bytes())


@pytest.mark.parametrize("name", sorted(set(PORTAL_SCHEMA_NAMES) - set(M4_SCHEMA_NAMES) - set(M5_SCHEMA_NAMES)
                                        - {"project-config-0.3"}))
def test_approved_schema_is_packaged_with_offline_references(name):
    filename = f"{name}.schema.json"
    assert files("reqspindle").joinpath("schemas", filename).read_bytes() == (
        PLAN / "schemas" / filename
    ).read_bytes()
    schema = portal_schema(name)
    Draft202012Validator.check_schema(schema)
    if name != "shared":
        check = validator(schema)
        check.validate(fixture(f"{name}.valid"))
        assert not check.is_valid(fixture(f"{name}.invalid"))


def test_canonical_vectors():
    for row in fixture("canonical-vectors"):
        if "raw_utf8" in row:
            actual = row["raw_utf8"].encode()
        else:
            actual = canonical_json(freeze(row["value"]))
            assert actual == row["canonical_utf8"].encode(), row["name"]
        assert sha256(actual).hexdigest() == row["expected_sha256"], row["name"]
    assert canonical_json(read_json(b'{"z":0,"a":1}')) == canonical_json(
        read_json(b'{"a":1,"z":0}')
    )


def test_canonical_lexemes():
    for row in fixture("canonical-lexemes"):
        raw = bytes.fromhex(row["input_hex"])
        if row["expected"] is None:
            with pytest.raises(ValueError):
                read_json(raw)
        else:
            actual = canonical_json(read_json(raw))
            assert actual == row["expected"].encode(), row["id"]
            assert sha256(actual).hexdigest() == row["sha256"], row["id"]


def test_frozen_value_owns_nested_state():
    original = {"rows": [{"value": "original"}]}
    frozen = freeze(original)
    original["rows"][0]["value"] = "modified"
    with pytest.raises(TypeError):
        frozen["rows"][0]["value"] = "modified"
    assert canonical_json(frozen) == b'{"rows":[{"value":"original"}]}\n'
