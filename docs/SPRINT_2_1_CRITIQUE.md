# Sprint 2.1 — Critical Review & Critique Log

- **Type:** `[Critic]` sovereign review (CLAUDE.md §5) — on-demand, director-requested
- **Date:** 18 June 2026
- **Reviewer stance:** the work is flawed until proven otherwise; findings grounded in real files/lines, never memory
- **Scope reviewed:** the actual repo artifacts as of Sprint 2 Wave 0 — IR schema, `java_ast` envelope schema, the parsing spike + committed sample, the Python ingest boundary, CLI, pipeline skeleton, tests, CI, ADRs 0001–0006, and the guardrail docs
- **Companion artifacts:** `../../Phase1_Sprint2.1_Execution_Plan.md` (the remediation sprint) · `../../Phase1_Sprint_Backlog.xlsx` (deferred items, tagged by owning sprint)

> This is the durable record of the critique so a future session does not re-litigate settled
> dispositions (CLAUDE.md §10). Each finding carries a **disposition**: `2.1` (fixed in Sprint 2.1),
> `SPLIT` (part in 2.1, remainder in backlog with an owning sprint), `BACKLOG` (deferred, tagged),
> or `ACCEPTED` (conscious trade-off, logged so it is not re-opened without new evidence).

---

## 1. Verdict

**PASS for the Sprint 1 / Wave-0 exit bar — with three contract-level majors to close *now*, in the
authoring window, before story 3.1 builds the production sidecar and freezes the `java_ast` envelope.**

Nothing reviewed violates current scope: CI is green, the IR schema validates its sample, the
envelope schema validates the spike output, the guardrails are committed, and ADR-0006 is recorded
with spike evidence. No *blocker*. But several gaps are cheap to fix while the schemas are still
malleable and expensive to fix once 3.1 hardens against them — hence a dedicated review-and-fix
sprint (2.1) inserted between Sprint 2 Wave 0 (done) and Waves 1–4 (pending).

## 2. What holds up (to prevent over-correction)

The IR-at-the-center decoupling (N+M not N×M), the hybrid deterministic-first engine, and the
sidecar-over-in-process-JVM choice are all correctly reasoned, and the ADRs honestly record the
alternatives. The schema's *strictness gradient* — `additionalProperties:false` on structural nodes,
deliberately permissive on behavior bodies — is a sophisticated and correct call. The `*_resolved`
flags on every reference in `java_ast.schema.json` are excellent: downstream stages can see exactly
what the symbol solver bound. Tests are skip-guarded so the gate stays green anywhere. The Wave-0
spike disproving its *own* resolver (records on JDK 11) is exactly the evidence-first posture the
plan preaches.

## 3. Findings (grounded, with dispositions)

Severity: `blocker | major | minor | nit`. Location is the real file/line.

### Major

| ID | Sev | Location | What's wrong | Why it matters | Disposition |
|---|---|---|---|---|---|
| **M1** | major | `schemas/java_ast.schema.json` `method` (84–97); `source` (12–20) | The envelope carries **no method body, no source range, no line span** (confirmed on the committed sample — method keys are exactly name/return_type/return_type_resolved/parameters/throws/modifiers/annotations). Yet the IR requires `behavior` and leans on `behavior.source_excerpt`/`statements` (`ir.schema.json` 158–168). | ADR-0001's anti-hallucination rule requires every LLM translation to be **AST-grounded with source**. As drawn, the inbound adapter has no grounded way to populate `source_excerpt`; it would have to re-open files by positions the envelope never carries. No execution plan addresses where bodies/positions come from. This is the single most important still-open contract decision. | **SPLIT** → 2.1 **R5** (add `source_span` + raw body text to the envelope; spike proves it; sample updated) + backlog **3.1b** (production sidecar populates them, **S2**) |
| **M2** | major | `schemas/examples/greeting_service.ir.json` `apiKey` (89–101); `JavaAstSpike.java` (64); `docs/abstraction-policy.md` §2 | Detection surface is **AST-only**: the spike walks only `**/src/main/java/**`, so `src/main/resources/application.yml|.properties` is invisible. The fixture also encodes an impossible Spring construct — `apiKey` is simultaneously `@Value`-annotated, `final`, **and** given a placeholder *literal initializer*; in real Spring the secret lives in externalized config, not a Java literal. | The whole ADR-0004 guarantee depends on detecting secrets where they actually live. If the abstraction model assumes secrets are code literals, E6 will pass its benchmark and miss the dominant real-world case (secrets in config/env). | **SPLIT** → 2.1 **R7** (correct the fixture to model an externalized secret; update the policy to state the scan surface includes resources/config/`.env`) + backlog **6.7** (config/resource/`.env` detection + IR representation of externalized-config secrets, **S4 / E6**) |
| **M3** | major | `ir.schema.json` `method.confidence` (196–199); no `provenance`/`rule_eligible` anywhere | ADR-0001 commits: "the IR must mark which units are **rule-eligible vs. logic blocks**; confidence scoring must record **how each unit was produced**." The schema has only a nullable `confidence` number on `method` — no provenance, no rule-eligibility flag, nothing finer than method granularity. | The S6 per-unit confidence report and the merge gate depend on provenance. Retrofitting it after generators exist is a schema-churn event; adding the fields during authoring is free. | **SPLIT** → 2.1 **R6** (add `provenance` + `rule_eligible` to the IR `method`/`statement`) + backlog **9.5** (generators/LLM path populate & the gate enforces it, **S5 / E9–E10**) |

### Minor

| ID | Sev | Location | What's wrong | Why it matters | Disposition |
|---|---|---|---|---|---|
| **m4** | minor | `greeting_service.ir.json` 24–59 | Two sources of truth for routing: raw `@RequestMapping`/`@GetMapping` annotations **and** a pre-composed `route.path` both persist; a generator can read either and they can diverge. | Contract ambiguity that will surface as subtle routing bugs once two generators exist. Cheap to resolve by decree now. | **2.1 R6** (declare `route` the derived authoritative projection; decide raw-annotation retention) |
| **m5** | minor | `ir.schema.json` `route` 131–132 | `path_variables`/`query_params` are bare string arrays; types/defaults/required live separately on `parameters` and must be re-joined by name. | FastAPI generation needs typed params with defaults inline; the bare-string shape forces a fragile name-join. | **SPLIT** → 2.1 **R6** (enrich to typed objects: name/type/required/default) + backlog **8.6** (generator-driven refinement to exact FastAPI needs, **S5 / E8**) |
| **m6** | minor | `ir.schema.json` `method`/`persistence`; `greeting_service.ir.json` 170–181 | Spring Data **derived queries** (`findBy…And…`, `countBy`, `@Query` JPQL) are unmodeled — `findByMessage` is `body.representation: opaque` with no excerpt, so the query semantics (which live in the method *name*) are unrepresented. | A whole repository sublanguage with no IR home; translation to SQLAlchemy will guess or drop it. Needs the adapter to design it. | **BACKLOG** → **5.5** derived-query + `@Query` modeling in IR and adapter (**S4 / E5**) |
| **m7** | minor | `JavaAstSpike.java` 93–103; `java_ast` `type` 52–71; `ir.schema.json` `clazz` 238–271 | **Nested/inner types are unrepresentable end-to-end**: the spike walks only top-level `ClassTree` decls, and neither schema has a nested-types field. Static nested DTOs/config classes silently vanish. | Common in Spring; silent loss violates "fail loud" and corrupts the IR's structural completeness. | **SPLIT** → 2.1 **R4/R5** (add `nested_types`/`nested_classes` to both schemas; spike recurses; sample updated) + production population rides backlog **3.1b** (**S2**) |
| **m8** | minor | `ingest/java_ast.py` 50–63 | `run_sidecar_spike` accepts the envelope on `out.exists()` alone — it ignores `proc.returncode` **and** `resolution_summary.diagnostic_errors`. The committed sample reports **100 resolution errors** yet would read as success. | Opposite of Hard Rule 4 (fail loud): a degraded parse is silently trusted. | **2.1 R1** (gate on return code + a resolution-completeness threshold; test degraded/failed envelopes) |
| **m9** | minor | `ir/schema.py` `validate_ir` 42–44; pattern at `ir.schema.json` 41–44 | The validator accepts **any** semver in `ir_version`; a future `2.0.0` document validates clean against the v1 schema. | For a contract whose value is careful versioning (ADR-0002), version mismatch goes undetected at validation time. | **2.1 R2** (major-version compatibility check; clear mismatch error) |
| **m10** | minor | `.github/workflows/ci.yml` (whole file); `tests/test_java_ast_ingest.py` 19 | The Java side is **never exercised in CI** (no JDK; the live test is skip-guarded against a path *outside* the repo). The committed sample JSON and the spike that produces it can drift freely. | The resolved-type evidence ADR-0006 rests on is never re-verified — "evidence over assertion" undermined for the Java half. | **2.1 R3** (JDK CI job: compile + run the spike against an in-repo fixture; regenerate/diff the sample) |
| **m11** | minor | `.github/workflows/ci.yml` 21–22 | `requires-python>=3.11` but CI runs **3.12 only** — the stated floor is unverified. | A 3.12-only regression against the 3.11 floor would ship undetected. | **2.1 R3** (Python 3.11/3.12 matrix) |
| **pipe** | minor | `pipeline.py` 71–77 | `run_pipeline` raises; `PIPELINE_ORDER` has **no stage-runner/error-policy contract** (fail-fast vs continue, `StageResult` aggregation, error propagation). | Fine now, but the execution contract must exist before S3 wires the walking skeleton; defining it cold later invites inconsistency. | **BACKLOG** → **11.1b** stage-runner execution contract (**S3 / E11**) |
| **log** | minor | Python package (no logging anywhere) | CLAUDE.md §7 asks for "meaningful logs/metrics at decision points"; there is zero logging (only `typer.echo`). | Retrofitting observability across 11 stages later is far more work than seeding it now. | **BACKLOG** → **11.5** structured logging/observability (**S3 / E11**) |

### Nit

| ID | Location | What's wrong | Disposition |
|---|---|---|---|
| n1 | `ir.schema.json` 35–38 | IR `diagnostics` is untyped (`items:{type:object}`) while `java_ast` types its diagnostics — inconsistent, and weak for a fail-loud system. | **2.1 R4** (type IR diagnostics to mirror the envelope) |
| n2 | `cli.py` 40 | `validate-ir` lets a malformed-JSON file throw a raw traceback instead of a clean `INVALID`. | **2.1 R8** |
| n3 | `cli.py` 64 | `convert` exits `2`, colliding with the conventional "CLI usage error" code. | **2.1 R8** |
| n4 | `ingest/java_ast.py` 32 vs `ir/schema.py` 16 | `jsonschema` imported lazily in one module, eagerly in the other — pick one rationale. | **2.1 R8** |
| n5 | `ir.schema.json` `modules` 31–34 | `modules` permits an empty array — a no-op conversion validates as OK. | **2.1 R4** (decide a `minItems`/validation rule) |

## 4. Accepted trade-offs (logged; do not re-open without new evidence)

| ID | Observation | Why accepted | Revisit |
|---|---|---|---|
| **A1** | The LLM logic path reads `behavior.source_excerpt` — i.e. **Java text rides inside the IR**, so the Python-targeting model is not framework-agnostic, bending Hard Rule 1 ("no Java concept leaks into a generator") for the logic path. | Pragmatic and likely necessary: faithful logic translation needs the source. The seam is conscious, confined to the LLM path, and the *deterministic* generators remain Java-free. | Documented in **2.1 R9** (ADR-0001/0002 addendum). Re-evaluate if a second source language joins. |
| **A2** | The IR is "framework-agnostic" in ambition but **Spring/JPA-shaped** in practice (`stereotype`, `route`, `persistence` enums), so ADR-0002's bidirectional/N+M promise is weaker than stated. | Correct for Phase 1 (only Spring→FastAPI). Premature generalization would be gold-plating (§5.4). | **BACKLOG 2.4** — re-evaluate the enums when a 2nd source or non-web target is added (**P2 / E2**). |
| **A3** | Behavioral equivalence depends on building **and running arbitrary customer Java** in isolated, no-network containers (ADR-0005), validated only against curated services chosen for "builds and starts cleanly" and `<5 kLOC`. The hardest, most differentiating capability is back-loaded to S5–S6 and proven only on easy targets. | Sequencing is defensible (walking-skeleton-first), but the risk is real: real enterprise services rarely start without their environment. | **BACKLOG 10.6** — design a characterization/consumer-driven-contract **hedge** so equivalence degrades gracefully instead of being all-or-nothing (**S5 / E10**); added to the risk log. |
| **A4** | Whole-repo single-pass `task.analyze()` + one in-memory JSON envelope; one bad file degrades resolution for the whole batch (the records-on-JDK-11 case). Untested above 5 kLOC. | Acceptable for the spike and the MVP benchmark cap. | **BACKLOG 3.3** — scale strategy: per-file fault isolation, incremental parse, envelope streaming (**P2 / E3**). |

## 5. Disposition summary

- **Fixed in Sprint 2.1 (fully):** m4, m8, m9, m10, m11, n1–n5 → stories **R1, R2, R3, R4, R8**, plus the doc/ADR work in **R9**.
- **Split (2.1 + backlog):** M1 (R5 + 3.1b), M2 (R7 + 6.7), M3 (R6 + 9.5), m5 (R6 + 8.6), m7 (R4/R5 + 3.1b).
- **Backlog only (deferred, tagged):** m6 → 5.5 (S4) · pipe → 11.1b (S3) · log → 11.5 (S3) · A2 → 2.4 (P2) · A3 → 10.6 (S5) · A4 → 3.3 (P2).
- **Director-approval checkpoints (CLAUDE.md §12 — contract/trust-boundary surface):** **R4, R5, R6** (IR + envelope schema), and the scan-surface policy in **R7**. These must be approved before execution.

The actionable plan, sequencing, and exit gate are in `../../Phase1_Sprint2.1_Execution_Plan.md`; every deferred
item above is a row in `../../Phase1_Sprint_Backlog.xlsx` tagged with its owning sprint.

---

*Prepared 18 June 2026 in `[Critic]` mode. Re-critique after Sprint 2.1 fixes apply the "nothing new"
exit rule (§5.4): when a re-review surfaces no new blocker/major beyond accepted trade-offs, declare PASS and resume Sprint 2 Wave 1.*
