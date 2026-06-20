# Sprint 1 — Acceptance & Sign-off

- **Sprint:** Phase 1 · Sprint 1 — Foundation & Skeleton Scaffolding
- **Date:** 18 June 2026
- **Verdict:** ✅ **Accepted** (automated gate green; two carried items, both non-blocking)
- **Scope reminder:** Sprint 1 is **1 of 6** sprints in Phase 1. This sign-off covers the
  foundation only — it does **not** mean Phase 1 / the MVP is complete. `convert` is still
  a stub; the conversion pipeline is built across Sprints 2–6.

## Stories delivered

| Story | Title | Status |
|---|---|---|
| 1.1 | Scaffold repo, package & CLI (uv) | ✅ Done |
| 1.2 | Wire automated gate (ruff / mypy / pytest + CI) | ✅ Done |
| 1.3 | Agent guardrails (CLAUDE.md, ADRs 0001–0005, DoD, spec template) | ✅ Done |
| 1.4 | Architecture baseline + library catalog v1 + abstraction policy v1 | ✅ Done |
| 2.1 | IR JSON Schema v1 + validating sample + tests | ✅ Done |
| 12.1 | Benchmark registry | ✅ Done (BM-01 registered) |

## Gate evidence (dev machine, 18 June 2026)

Run from `code-convertion/`:

```
uv run pytest                 -> 8 passed
uv run ruff check .           -> All checks passed!   (after UP042 fix: StrEnum)
uv run ruff format --check .  -> 7 files already formatted
uv run mypy                   -> Success: no issues found in 7 source files
uv run code-convertion version
                              -> code-convertion 0.1.0 (IR schema v1.0.0)
uv run code-convertion validate-ir schemas/examples/greeting_service.ir.json
                              -> VALID
```

The gate also proved it catches real defects: ruff flagged `UP042` on `class Stage(str, Enum)`,
which was corrected to `enum.StrEnum`. This is the gate fulfilling its role as the QA
substitute in a vibe-coded build.

## Sprint 1 exit criteria — status

| Exit criterion | Status | Notes |
|---|---|---|
| Gate green on the wired repo | ✅ Local | CI workflow present; runs on first push to GitHub |
| IR schema v1 validates a sample doc | ✅ | `test_ir_schema` — valid sample + 3 rejected variants |
| Guardrail artifacts committed | ◑ | Files present; `git init` + commit pending on dev machine |
| ≥ 3 benchmark services identified | ◑ | **1 of 3** registered (BM-01 = `CC-Test-Repo-1`) |

## Carried into Sprint 2 (non-blocking)

1. **Git** — `git init -b main` + first commit, then push so the CI gate runs on GitHub.
2. **Benchmark count** — add two more OSS Spring candidates, or consciously narrow the MVP
   to the single primary benchmark (BM-01). `[PO]` decision.

## Definition of Done check

Per `DEFINITION_OF_DONE.md`: spec-backed, type-clean (`mypy --strict`), lint/format clean,
tests present and green, no secrets committed. **Met.**

---

*Next: Sprint 2 — Java ingestion (JavaParser + SymbolSolver), source analyzer, and IR
hardening. See `../../Phase1_Execution_Plan.md` §5.*
