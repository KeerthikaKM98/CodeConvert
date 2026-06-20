# Architecture Baseline (Phase 1)

This is the baselined architecture for Phase 1. It summarizes the design from the
master plan (`../../../Java_to_Python_Converter_Execution_Plan.md`, v2.1) at the level
the build needs, and points to the ADRs that fix each major decision.

## 1. Principles (enforced by the gate and `CLAUDE.md`)

1. **IR at the center** — source/target are pluggable adapters/generators around a
   stable IR (ADR-0002).
2. **Deterministic-first, LLM-second** — rules for structure, constrained LLM for
   arbitrary logic (ADR-0001).
3. **Sensitive data never crosses the trust boundary** — abstract before, re-inject
   inside, local-only vault (ADR-0004).
4. **Correctness is earned with evidence** — structural gate now, behavioral
   equivalence from Sprint 5.
5. **Fail loud** — explicit failures / annotated `TODO`s; nothing silently dropped.

## 2. Logical components

| Component | Phase 1 status | Module (planned) |
|---|---|---|
| Trigger & orchestration (CLI, GitHub Action) | CLI skeleton (S1) → full (S6) | `cli.py`, `pipeline.py` |
| Source analyzer (build/framework/classify/deps) | S2 | `analyzer/` |
| Java parser & semantic model | S2 | `parser/` |
| **IR core** | **v1 (S1)** | `ir/` + `schemas/ir.schema.json` |
| Spring source adapter (Java → IR) | skeleton S3 → full S4 | `adapters/spring/` |
| Abstraction layer + secure vault | skeleton S3 → full S4 | `abstraction/`, `vault/` |
| Target selection engine | skeleton S3 → full S4 | `selection/` |
| Target generators (IR → Python) | skeleton S3 → full S5 | `generators/fastapi/`, `generators/flask/` |
| LLM translation service | S5 | `llm/` |
| Re-injection layer | skeleton S3 → full S4 | `reinjection/` |
| Validation harness + testing layer | S5–S6 | `validation/`, `testing/` |
| Git integration & reporting | S3 → S6 | `git/`, `reporting/` |

## 3. The pipeline (ordered)

`baseline → analyze → parse → lift_ir → abstract → select_target → generate →
translate_logic → reinject → assemble → validate`

This order is encoded in `pipeline.py` (`PIPELINE_ORDER`). Sprint 1 fixes the contract
and ordering only; a thin slice through every stage runs end-to-end in Sprint 3 (M1).

## 4. Deployment & trust boundary

The reusable conversion core is a CLI/service; each Git platform is a thin adapter.
The abstraction layer, vault, and re-injection run **inside the customer's trust
boundary** (their CI runner / on-prem), which is what makes the data-protection
guarantee enforceable (ADR-0004). Phase 1 targets GitHub (App + Action) on top of the
CLI core.

## 5. Technology baseline (Phase 1)

- **Engine language:** Python 3.11+ (`uv`).
- **Source parsing (S2+):** JavaParser + SymbolSolver (via a JVM bridge or service).
- **IR:** typed, JSON-Schema-backed (`schemas/ir.schema.json`).
- **Generation (S5):** templating + programmatic Python AST (LibCST/`ast`).
- **LLM (S5):** model-agnostic provider, deterministic settings, content-hash cache.
- **Target stack:** FastAPI / Flask, Pydantic v2, SQLAlchemy + Alembic, pytest (ADR-0003).
- **Privacy/assurance (S4–S6):** secret/PII detectors, encrypted local vault, golden-
  master + contract capture, differential equivalence.

## 6. Open items to baseline during Phase 1

- JavaParser integration approach (in-process JVM bridge vs. sidecar service) — decide in S2 (new ADR).
- LLM provider abstraction and default model — decide in S5 (new ADR).
- Schema packaging for wheels (currently resolved by repo walk-up) — revisit when distributing.
