"""Python side of the Java parsing boundary (ADR-0006).

The sidecar is a separate JVM process that resolves Java types and emits a versioned
``java_ast`` JSON envelope (``schemas/java_ast.schema.json``). Wave 0 ships the
zero-dependency spike resolver (JDK compiler API); story 3.1 swaps in the
JavaParser + SymbolSolver fat-jar behind the *same* envelope. This module invokes the
sidecar and validates what comes back, so downstream stages can trust the contract.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import jsonschema

_REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = _REPO_ROOT / "schemas" / "java_ast.schema.json"
SPIKE_PATH = _REPO_ROOT / "java-sidecar" / "spike" / "JavaAstSpike.java"

Envelope = dict[str, Any]


def load_schema() -> dict[str, Any]:
    """Load the java_ast envelope JSON Schema."""
    schema: dict[str, Any] = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return schema


def validate_envelope(doc: Envelope) -> None:
    """Validate a parsed envelope against the schema. Raises on the first violation."""
    jsonschema.validate(doc, load_schema())


def assess_resolution(envelope: Envelope) -> tuple[int, int]:
    """Return ``(types, diagnostic_errors)`` from the envelope's resolution summary."""
    summary = envelope.get("resolution_summary") or {}
    return int(summary.get("types", 0)), int(summary.get("diagnostic_errors", 0))


def _load_envelope(path: Path) -> Envelope:
    """Read and JSON-parse an envelope file, failing loud on malformed JSON."""
    try:
        envelope: Envelope = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"sidecar emitted invalid JSON: {exc}") from exc
    return envelope


def _enforce_resolution(envelope: Envelope, max_diagnostic_errors: int | None) -> None:
    """Fail loud (Hard rule 4) when resolution errors exceed the policy maximum."""
    if max_diagnostic_errors is None:
        return
    _, errors = assess_resolution(envelope)
    if errors > max_diagnostic_errors:
        raise RuntimeError(
            f"sidecar resolution incomplete: {errors} error(s) exceed the "
            f"allowed maximum of {max_diagnostic_errors}"
        )


def run_sidecar_spike(
    source_root: Path | str,
    *,
    java: str = "java",
    spike: Path = SPIKE_PATH,
    timeout: float = 120.0,
    max_diagnostic_errors: int | None = None,
) -> Envelope:
    """Run the zero-dependency spike via JDK single-file launch and return the envelope.

    Writes to a temp file (not stdout) so the result is never mixed with compiler chatter.
    Fails loud (Hard rule 4) on a non-zero exit, a missing envelope, malformed JSON, or -
    when ``max_diagnostic_errors`` is set - a resolution summary that exceeds it (the
    spike runs without the framework classpath, so the default leaves the gate open and
    lets callers opt into a completeness policy). The production resolver (story 3.1) will
    replace this with ``java -jar java-sidecar.jar`` behind the same envelope contract.
    """
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "java_ast.json"
        proc = subprocess.run(
            [java, str(spike), str(source_root), str(out)],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"sidecar exited {proc.returncode}: {proc.stderr[:500]}")
        if not out.exists():
            raise RuntimeError(
                f"sidecar produced no envelope (exit {proc.returncode}): {proc.stderr[:500]}"
            )
        envelope = _load_envelope(out)
    _enforce_resolution(envelope, max_diagnostic_errors)
    return envelope
