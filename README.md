# code-convertion

A Git-native, AST-guided, LLM-assisted platform that converts enterprise **Java**
applications into runnable **Python** projects — with intelligent target-framework
selection, privacy-preserving abstraction & re-injection, and pre/post-conversion
equivalence testing.

> **Status:** Phase 1 (Foundation & MVP) · **Sprint 1 complete** ✅ — gate green
> (8 tests, ruff, ruff-format, mypy). **Next: Sprint 2** (JavaParser + source analyzer).
> The end-to-end `convert` pipeline lands in Sprint 3 (M1); it is a stub until then.
> See `../Phase1_Execution_Plan.md`, `docs/SPRINT_1_ACCEPTANCE.md`, and
> `../Java_to_Python_Converter_Execution_Plan.md` for the full plan.

## Architecture in one line

A framework-agnostic **Intermediate Representation (IR)** sits between pluggable
Java source adapters and Python target generators. Everything — abstraction,
target selection, testing — operates on the IR. The IR contract is
[`schemas/ir.schema.json`](schemas/ir.schema.json).

## Quickstart

```bash
# from this directory (requires uv: https://docs.astral.sh/uv/)
uv sync --dev                 # create venv + install runtime and dev deps

uv run code-convertion version          # print tool + IR schema version
uv run code-convertion validate-ir schemas/examples/greeting_service.ir.json

# the gate (must be green before any merge)
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

## Repository map

| Path | Purpose |
|---|---|
| `src/code_convertion/` | The conversion core (Python package). |
| `src/code_convertion/ir/` | IR loader + schema validation. |
| `src/code_convertion/pipeline.py` | Ordered pipeline stages (skeleton until Sprint 3). |
| `src/code_convertion/cli.py` | Typer CLI entry point. |
| `schemas/ir.schema.json` | **IR JSON Schema v1** — the core contract. |
| `schemas/examples/` | Sample IR documents (validation fixtures). |
| `docs/architecture/` | Architecture baseline + ADRs. |
| `docs/` | Library-equivalence catalog, abstraction policy, spec template. |
| `benchmarks/` | Benchmark service registry + selection criteria. |
| `tests/` | Gate tests (schema + CLI). |
| `CLAUDE.md` | Agent operating rules for the vibe-coded build loop. |

## How this is built

This codebase is built with an AI coding agent under a single human director. The
[`CLAUDE.md`](CLAUDE.md) rules and the IR schema are the durable contract the agent
codes against, and the CI gate is the safety net that substitutes for a QA team.
See [`DEFINITION_OF_DONE.md`](DEFINITION_OF_DONE.md).
