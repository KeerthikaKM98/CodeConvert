# Definition of Done

A story is **done** only when every box below is checked. This is the contract that
lets us trust agent-generated code without a separate QA pass.

## Every story

- [ ] A spec exists (from `docs/module-spec-template.md`) and the implementation matches it.
- [ ] Code is fully type-hinted; `uv run mypy` is clean (strict).
- [ ] `uv run ruff check .` and `uv run ruff format --check .` pass.
- [ ] New/changed behavior is covered by tests in `tests/`; `uv run pytest` is green.
- [ ] No secret, PII, or real credential is committed (check diffs; `.env`/`vault/` are git-ignored).
- [ ] Diff is small and single-purpose; commit uses Conventional Commits and references the story id.
- [ ] Public interfaces have docstrings; non-obvious decisions noted inline or in an ADR.

## If the story touches the IR

- [ ] `schemas/ir.schema.json` updated and `ir_version` bumped if the change is structural.
- [ ] At least one sample in `schemas/examples/` exercises the new shape and validates.
- [ ] Schema tests updated; an ADR added if the change is architectural.

## If the story touches abstraction / re-injection

- [ ] Detection runs inside the trust boundary; nothing sensitive is written to a sanitized artifact.
- [ ] Re-injection completeness is verified (unresolved placeholder = hard fail) and tested.
- [ ] A leakage test covers the new path.

## If the story produces generated Python (Sprint 3+)

- [ ] Generated project passes the structural gate (syntax, imports, dependency install, build/run smoke).
- [ ] From Sprint 5+: behavioral equivalence checked against the captured baseline oracle.

## Sprint exit

- [ ] All sprint stories meet the above on the benchmark suite.
- [ ] CI is green on `main`; the benchmark/regression suite runs on every change.
