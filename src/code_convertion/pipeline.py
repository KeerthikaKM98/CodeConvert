"""Conversion pipeline orchestration (skeleton).

The ordered stages mirror the master plan's pipeline. Sprint 1 fixes the contract
and ordering only; stage bodies are implemented from Sprint 3 (the walking
skeleton / M1) onward.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class Stage(StrEnum):
    """Ordered conversion pipeline stages."""

    BASELINE = "baseline"
    ANALYZE = "analyze"
    PARSE = "parse"
    LIFT_IR = "lift_ir"
    ABSTRACT = "abstract"
    SELECT_TARGET = "select_target"
    GENERATE = "generate"
    TRANSLATE_LOGIC = "translate_logic"
    REINJECT = "reinject"
    ASSEMBLE = "assemble"
    VALIDATE = "validate"


PIPELINE_ORDER: tuple[Stage, ...] = (
    Stage.BASELINE,
    Stage.ANALYZE,
    Stage.PARSE,
    Stage.LIFT_IR,
    Stage.ABSTRACT,
    Stage.SELECT_TARGET,
    Stage.GENERATE,
    Stage.TRANSLATE_LOGIC,
    Stage.REINJECT,
    Stage.ASSEMBLE,
    Stage.VALIDATE,
)


@dataclass(frozen=True)
class ConversionRequest:
    """Inputs for a single conversion run."""

    repo_path: str
    source_branch: str
    target: str = "auto"


@dataclass
class StageResult:
    """Outcome of one pipeline stage."""

    stage: Stage
    ok: bool
    detail: str = ""


@dataclass
class ConversionResult:
    """Aggregate result of a pipeline run."""

    request: ConversionRequest
    results: list[StageResult] = field(default_factory=list)


def run_pipeline(request: ConversionRequest) -> ConversionResult:
    """Run the end-to-end pipeline (not yet implemented).

    Stages are wired thinly end-to-end in Sprint 3 (M1) and deepened thereafter.
    """
    msg = "Pipeline stages are implemented from Sprint 3 (walking skeleton) onward."
    raise NotImplementedError(msg)
