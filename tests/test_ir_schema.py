"""Sprint 1 exit criterion: the IR schema validates a representative sample doc."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from code_convertion.ir import iter_ir_errors, load_schema, validate_ir

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = REPO_ROOT / "schemas" / "examples" / "greeting_service.ir.json"


def _sample() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(SAMPLE.read_text(encoding="utf-8"))
    return data


def test_schema_loads_and_is_identified() -> None:
    schema = load_schema()
    assert str(schema["$id"]).endswith("ir.schema.json")
    assert schema["title"]


def test_sample_document_is_valid() -> None:
    assert iter_ir_errors(_sample()) == []
    validate_ir(_sample())  # must not raise


def test_missing_required_field_is_invalid() -> None:
    doc = _sample()
    del doc["ir_version"]
    errors = iter_ir_errors(doc)
    assert errors
    assert any("ir_version" in message for message in errors)


def test_unknown_property_is_rejected() -> None:
    doc = _sample()
    doc["unexpected_top_level_key"] = True
    assert iter_ir_errors(doc)


def test_placeholder_classification_is_constrained() -> None:
    doc = _sample()
    service = doc["modules"][0]["classes"][1]
    service["fields"][2]["initializer"]["classification"] = "not-a-real-class"
    assert iter_ir_errors(doc)


def test_incompatible_ir_version_is_rejected() -> None:
    doc = _sample()
    doc["ir_version"] = "2.0.0"
    assert any("ir_version" in m and "incompatible" in m for m in iter_ir_errors(doc))
    with pytest.raises(ValueError, match="incompatible"):
        validate_ir(doc)


def test_compatible_minor_version_is_accepted() -> None:
    doc = _sample()
    doc["ir_version"] = "1.4.2"  # same major -> still valid
    assert iter_ir_errors(doc) == []
    validate_ir(doc)  # must not raise


def test_empty_modules_is_rejected() -> None:
    doc = _sample()
    doc["modules"] = []  # R4.3: a zero-module conversion must fail loud
    assert iter_ir_errors(doc)


def test_route_param_must_be_typed() -> None:
    doc = _sample()
    route = doc["modules"][0]["classes"][0]["methods"][0]["route"]
    route["path_variables"] = ["name"]  # R6.3: bare strings no longer allowed
    assert iter_ir_errors(doc)


def test_method_provenance_is_constrained() -> None:
    doc = _sample()
    method = doc["modules"][0]["classes"][0]["methods"][0]
    method["provenance"] = "rule"  # R6.1: valid provenance
    method["rule_eligible"] = True
    assert iter_ir_errors(doc) == []
    method["provenance"] = "guess"  # not in {rule, llm, todo}
    assert iter_ir_errors(doc)


def test_nested_classes_are_supported() -> None:
    doc = _sample()
    doc["modules"][0]["classes"][0]["nested_classes"] = [{"name": "Inner", "kind": "class"}]  # R4.2
    assert iter_ir_errors(doc) == []
