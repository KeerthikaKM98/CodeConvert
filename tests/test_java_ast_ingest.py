"""Tests for the Java ingestion boundary (ADR-0006).

The envelope-validation test always runs. The live spike tests are skip-guarded on a JDK
(``javac``) and, for BM-01, its sources, so the gate stays green in any environment.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest

from code_convertion.ingest import java_ast

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SAMPLE = _REPO_ROOT / "java-sidecar" / "spike" / "sample-output" / "spring_crud_api.java_ast.json"
_BM01 = _REPO_ROOT.parent / "Test Repos" / "Local" / "spring-crud-api"
_FIXTURE = _REPO_ROOT / "tests" / "fixtures" / "mini_spring"


def test_sample_envelope_validates() -> None:
    doc = json.loads(_SAMPLE.read_text(encoding="utf-8"))
    java_ast.validate_envelope(doc)  # raises if the committed sample drifts from the schema


def test_assess_resolution_reads_summary() -> None:
    env: dict[str, Any] = {"resolution_summary": {"types": 3, "diagnostic_errors": 7}}
    assert java_ast.assess_resolution(env) == (3, 7)
    assert java_ast.assess_resolution({}) == (0, 0)  # missing summary -> zeros


def test_load_envelope_rejects_malformed_json(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{ not json", encoding="utf-8")
    with pytest.raises(RuntimeError, match="invalid JSON"):
        java_ast._load_envelope(bad)


def test_enforce_resolution_is_policy_gated() -> None:
    env: dict[str, Any] = {"resolution_summary": {"types": 1, "diagnostic_errors": 100}}
    java_ast._enforce_resolution(env, None)  # no policy -> permitted
    java_ast._enforce_resolution(env, 100)  # at the limit -> permitted
    with pytest.raises(RuntimeError, match="resolution incomplete"):
        java_ast._enforce_resolution(env, 0)  # over the limit -> fail loud


def test_run_sidecar_spike_fails_loud_on_nonzero_exit(tmp_path: Path) -> None:
    # Drive the wrapper with a launcher that cannot run a .java file (Python), exercising
    # the non-zero-exit branch without needing a JDK.
    with pytest.raises(RuntimeError, match="exited"):
        java_ast.run_sidecar_spike(tmp_path, java=sys.executable)


@pytest.mark.skipif(shutil.which("javac") is None, reason="needs a JDK (javac) on PATH")
def test_spike_parses_inrepo_fixture() -> None:
    doc = java_ast.run_sidecar_spike(_FIXTURE)
    java_ast.validate_envelope(doc)
    by_name = {t["simple_name"]: t for t in doc["types"]}
    assert {"Widget", "NamedWidget"} <= set(by_name)
    # Project inheritance resolves with no classpath (the spike's core guarantee).
    assert by_name["NamedWidget"]["superclass"] == "com.example.mini.Widget"
    assert by_name["NamedWidget"]["superclass_resolved"] is True


@pytest.mark.skipif(
    shutil.which("javac") is None or not _BM01.exists(),
    reason="needs a JDK on PATH and the BM-01 sources",
)
def test_spike_parses_bm01_with_resolved_types() -> None:
    doc = java_ast.run_sidecar_spike(_BM01)
    java_ast.validate_envelope(doc)
    by_name = {t["simple_name"]: t for t in doc["types"]}

    # JDK inheritance resolves with no classpath.
    rnf = by_name["ResourceNotFoundException"]
    assert rnf["superclass"] == "java.lang.RuntimeException"
    assert rnf["superclass_resolved"] is True

    # Project inheritance resolves to a fully-qualified name.
    impls = {i["type"] for i in by_name["DefaultProductService"]["interfaces"]}
    assert "com.example.catalog.product.ProductService" in impls

    # Entity field types resolve to FQNs.
    product_fields = {f["name"]: f for f in by_name["Product"]["fields"]}
    assert product_fields["id"]["type"] == "java.util.UUID"
    assert product_fields["price"]["type"] == "java.math.BigDecimal"
