"""Load and validate IR documents against the versioned JSON Schema.

The canonical schema lives at ``schemas/ir.schema.json`` in the repository root.
We resolve it by walking up from this module so the loader works for in-tree
(editable) development. Packaging the schema as wheel data is tracked for a later
sprint; until then the walk-up resolution is the supported path.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import jsonschema

IR_SCHEMA_VERSION = "1.0.0"

_SCHEMA_RELPATH = Path("schemas") / "ir.schema.json"


def _find_schema_path() -> Path:
    """Locate ``schemas/ir.schema.json`` by walking up from this file."""
    here = Path(__file__).resolve()
    for parent in (here, *here.parents):
        candidate = parent / _SCHEMA_RELPATH
        if candidate.is_file():
            return candidate
    msg = f"Could not locate {_SCHEMA_RELPATH} starting from {here}"
    raise FileNotFoundError(msg)


@lru_cache(maxsize=1)
def load_schema() -> dict[str, Any]:
    """Load and cache the IR JSON Schema as a dict."""
    with _find_schema_path().open(encoding="utf-8") as handle:
        schema: dict[str, Any] = json.load(handle)
    return schema


def _version_incompatibility(document: dict[str, Any]) -> str | None:
    """Return a message if the document's IR *major* version is unsupported, else None.

    Absence or a non-string ``ir_version`` is left to the schema (``required`` + pattern);
    this guard only catches a well-formed version whose major differs from the loader's, so
    a document authored for a future IR major is rejected rather than silently accepted.
    """
    declared = document.get("ir_version")
    if not isinstance(declared, str):
        return None
    declared_major = declared.split(".", 1)[0]
    current_major = IR_SCHEMA_VERSION.split(".", 1)[0]
    if declared_major != current_major:
        return (
            f"ir_version: {declared} is incompatible with IR schema major "
            f"v{current_major} (loader supports {IR_SCHEMA_VERSION})"
        )
    return None


def validate_ir(document: dict[str, Any]) -> None:
    """Validate an IR document.

    Raises ``jsonschema.ValidationError`` on a schema violation and ``ValueError`` when the
    document's ``ir_version`` major is incompatible with the loader (ADR-0002 versioning).
    """
    jsonschema.validate(instance=document, schema=load_schema())
    incompatibility = _version_incompatibility(document)
    if incompatibility is not None:
        raise ValueError(incompatibility)


def iter_ir_errors(document: dict[str, Any]) -> list[str]:
    """Return human-readable validation errors for a document (empty list = valid).

    Includes the ``ir_version`` compatibility check alongside JSON Schema errors.
    """
    validator = jsonschema.Draft202012Validator(load_schema())
    errors = sorted(validator.iter_errors(document), key=lambda err: list(err.absolute_path))
    messages = [
        f"{'/'.join(str(part) for part in err.absolute_path) or '<root>'}: {err.message}"
        for err in errors
    ]
    incompatibility = _version_incompatibility(document)
    if incompatibility is not None:
        messages.append(incompatibility)
    return messages
