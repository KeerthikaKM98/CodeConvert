"""Intermediate Representation (IR) — the framework-agnostic core contract.

Every source adapter lifts into the IR and every target generator reads from it,
so the IR schema is the stable interface the whole platform codes against.
"""

from __future__ import annotations

from code_convertion.ir.schema import (
    IR_SCHEMA_VERSION,
    iter_ir_errors,
    load_schema,
    validate_ir,
)

__all__ = [
    "IR_SCHEMA_VERSION",
    "iter_ir_errors",
    "load_schema",
    "validate_ir",
]
