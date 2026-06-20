# Sprint 2.1 — Progress Log

Durable context for stateless sessions. Plan: `../Phase1_Sprint2.1_Execution_Plan.md`.
Critique: `SPRINT_2_1_CRITIQUE.md`. Contract proposals (now applied): `SPRINT_2_1_APPROVAL_PACKAGE.md`.
Story tracking: `../Phase1_Sprint_Backlog.xlsx`.

## Track A + C — approval-free fixes (implemented)

| Story | Status | Evidence / notes |
|---|---|---|
| **R1** — sidecar fail-loud | Implemented | `ingest/java_ast.py`: `run_sidecar_spike` raises on non-zero exit; `_load_envelope` (malformed-JSON guard), `assess_resolution`, `_enforce_resolution` (opt-in `max_diagnostic_errors`). Tests added. |
| **R2** — ir_version gating | Implemented | `ir/schema.py`: `_version_incompatibility` major-compat; `validate_ir` raises `ValueError`, `iter_ir_errors` appends the message. Tests added. |
| **R8** — CLI/code nits | Implemented | `cli.py`: clean `INVALID` on malformed JSON; `convert` exits `3`; eager `jsonschema` import in `java_ast.py`. |
| **R3** — CI hardening | Drafted | `.github/workflows/ci.yml`: 3.11+3.12 matrix, JDK setup, `javac` spike compile, JDK-backed tests; in-repo fixture `tests/fixtures/mini_spring/`. Verified on first CI run with a JDK. |
| **R9** — accepted-seam ADR | Implemented | `docs/architecture/adr/0007-llm-reads-java-source-from-ir.md` (trade-off A1). |

## Track B — contract changes (APPROVED + APPLIED, Wave 3)

Director approved R4-R7, with **R6.2 = keep raw annotations + `route` authoritative**. Applied:

| Story | Change | Files |
|---|---|---|
| **R4** | Typed IR `diagnostics`; `nested_classes`/`nested_types` in both schemas; `modules` `minItems: 1` | `ir.schema.json`, `java_ast.schema.json` |
| **R5** | Envelope `sourceSpan` def + method `source_span` / `body_source` (schema only) | `java_ast.schema.json` |
| **R6** | IR method `provenance` + `rule_eligible`; statement `provenance`; `route` declared authoritative (schema description + `CLAUDE.md`); typed `routeParam` for path/query params | `ir.schema.json`, `CLAUDE.md` |
| **R7** | Corrected secret fixture (`apiKey` modeled as injected / `initializer: null`; real literal secret moved to `LEGACY_TOKEN`); explicit scan surface | `schemas/examples/greeting_service.ir.json`, `docs/abstraction-policy.md` |

Sample + tests kept in lockstep: the greeting sample now carries a typed path param and the corrected
fields; four new schema tests cover empty-modules, typed route params, provenance, and nested classes.

**Deliberately deferred (not done in 2.1):**
- **R5 spike emission** - `JavaAstSpike.java` does not yet *fill* `source_span`/`body_source`/`nested_types`;
  the schema now *allows* them (optional, so the committed envelope sample still validates). Emission +
  sample regeneration need a JDK (this sandbox has only a JRE). Production population is backlog **3.1b** (S2).
- **No `java_ast_version` / `ir_version` bump** - additive, optional, authoring-phase changes, no consumer
  yet (Hard rule 1, IR lifecycle).

## Verification status

- Done: **23/23 structural checks** - every R4-R7 change is present and correctly shaped; both schemas'
  `$ref`s resolve; greeting sample + corrected fixture shapes confirmed.
- Done: **`py_compile`** clean on all changed Python incl. the updated tests.
- Done: **R1/R2 logic** exercised against the real modules (fail-loud + version gate).
- Pending the dev machine: full `ruff`/`ruff format`/`mypy --strict`/`pytest`, JSON-Schema-**2020-12**
  validation (sandbox `jsonschema` is 2.x - no `Draft202012Validator`), and the Java CI job (no `javac`
  here). No network to install the toolchain or a 3.11+ interpreter.

> WARNING: a partial-write/mount glitch truncated several files mid-session; all were repaired via direct
> writes and re-verified. **Run `git diff` + the full gate before committing.**

## Gate hand-off - run on the dev machine

```bash
cd "<repo>/code-convertion"
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest
# with a JDK present, the sidecar fixture (and BM-01, if present) tests also run
```

## EX-2.1 - re-critique (interim)

Applying the "nothing new" rule against the applied changes: R4-R7 close their corresponding majors/minors
with **no new blocker/major** surfaced; the contract is internally consistent (refs resolve, sample
validates structurally, the fixture now models Spring faithfully). **Formal PASS is gated on the
dev-machine gate run.**

## Next

1. **Dev machine:** run the full gate (+ Java job with a JDK); confirm authoritative 2020-12 validation.
2. **R5 spike emission** + sample regen, then **3.1b** production population (Sprint 2).
3. **EX-2.1** formal acceptance (`SPRINT_2_1_ACCEPTANCE.md`), then resume **Sprint 2 Wave 1** (2.2, 3.1, 4.1).
