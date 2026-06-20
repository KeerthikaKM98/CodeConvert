# Sprint 2 — Progress Log

Durable context for stateless sessions. Plan: `../Phase1_Sprint2_Execution_Plan.md`.
Story tracking: `../Phase1_Sprint_Backlog.xlsx`.

## Wave 0 — Unblock (in progress)

| Item | Status | Evidence / notes |
|---|---|---|
| **ADR-0006** — Java-parsing strategy | ✅ Done | `docs/architecture/adr/0006-java-parsing-via-sidecar.md`. Decision: **sidecar emitting a versioned JSON envelope**, production resolver = JavaParser + SymbolSolver. |
| **java_ast envelope schema** | ✅ Done | `schemas/java_ast.schema.json` (draft 2020-12). Validates the spike sample; rejects unknown-property / bad-enum / missing-required variants. |
| **Parsing spike** | ✅ Done (runnable) | `java-sidecar/spike/JavaAstSpike.java` (zero-dep, JDK compiler API). On BM-01: **12 types**, resolved JDK + project inheritance, entity field FQNs, generic args, enum constants. Sample: `java-sidecar/spike/sample-output/spring_crud_api.java_ast.json`. |
| **Python boundary** | ✅ Done | `src/code_convertion/ingest/java_ast.py` drives the sidecar + validates the envelope; `tests/test_java_ast_ingest.py` (sample-validates always; live spike skip-guarded on JDK + BM-01). Proven end-to-end here. |
| **Production build def** | ✅ Done | `java-sidecar/pom.xml` (shaded fat-jar) + `java-sidecar/README.md`. `JavaAstParser` implementation is **story 3.1**. |
| **C2 — benchmarks** | ◑ Candidates registered | `benchmarks/registry.md`: BM-02 = spring-petclinic-rest (Apache-2.0, Maven, multi-entity); BM-03 = Gradle CRUD (license to verify). **Build/scoring pending** (no Maven/Gradle in build env). |
| **C1 — git + push** | ⛔ Blocked (hand-off) | The dev volume blocks git's file locking from the build sandbox (`Operation not permitted`). Must run on the dev machine. A partial `.git/` was created and could not be removed remotely — **delete it locally first** (see below). |

### C1 hand-off — run on the dev machine

```bash
cd "<repo>/code-convertion"
rm -rf .git                       # remove the partial .git created in-sandbox
git init -b main
git add -A
git commit -m "chore: initialize repository with Sprint 1 foundation"
git add -A && git commit -m "feat(ingest): Sprint 2 Wave 0 - Java sidecar + ADR-0006"
# verify gate, then publish:
uv run ruff check . && uv run mypy && uv run pytest
git remote add origin <your-github-remote>
git push -u origin main
```

> Gate note: this sandbox can't run the Python gate (uv pins a Python build it can't fetch
> here; the pip mirror lacks ruff/jsonschema≥4.21). New Python is `py_compile`-clean on 3.10
> and written to the 3.11 target + DoD (typed, lazy imports). Run the full gate on the dev
> machine before pushing.

## Pending — Waves 1–4 (next sessions)

- **Wave 1:** 2.2 IR model classes ‖ 3.1 production sidecar (JavaParser+SymbolSolver, classpath resolution) ‖ 4.1 build-system detection.
- **Wave 2:** 2.3 round-trip property tests ‖ 3.2 semantic extraction.
- **Wave 3:** 4.2 Spring classification → 4.3 dependency graph; finish C2 (clone/build/score BM-02, BM-03).
- **Wave 4:** SL structural IR lift → EX exit-gate validation + `SPRINT_2_ACCEPTANCE.md` + retro.

Critical path: ADR-0006 ✅ → 3.1 → 3.2 → 4.2 → 4.3 → SL → EX.
