# Benchmark Registry

The benchmark suite is the definition of progress: the captured oracles and these
services run in CI on every change so an agent edit cannot silently regress a
previously-passing conversion. Phase 1 needs **3–5 representative single-module Spring
Boot services**, at least one of which is the controlled "trivial" service used for the
Sprint 3 walking skeleton (M1).

## Selection criteria

A candidate service should be:

1. **Single-module Spring Boot** REST service (Maven or Gradle), Java 11–21.
2. **Builds and starts cleanly** from a known commit (a green starting point).
3. **Has tests** (any coverage; weak coverage is fine — the testing layer will
   characterize behavior, but some tests speed baseline capture).
4. **Exercises the MVP surface:** controllers + routing, a service layer, JPA/Spring
   Data persistence, validation, configuration, and ideally a secret/PII literal to
   exercise abstraction.
5. **Licensed** for our use (permissive OSS or owned by us).
6. **Bounded size** (roughly < 5 kLOC) so a full run is fast in CI.

## Scoring rubric (0–2 each; pick the highest, most diverse set)

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Build cleanliness | fails | builds, no tests | builds + green tests |
| MVP surface coverage | thin | partial | controllers+service+JPA+config |
| Abstraction signal | none | some config | real secret/PII literals present |
| Size/runtime fit | > 15 kLOC | 5–15 kLOC | < 5 kLOC |
| Diversity vs. others | duplicate | similar | adds a new shape |

## Registry

| ID | Service | Source | Build | Commit pin | Role | Status |
|---|---|---|---|---|---|---|
| **BM-01** | spring-crud-api — Product Catalog CRUD | [CC-Test-Repo-1](https://github.com/KeerthikaKM98/CC-Test-Repo-1.git) | TBD (Maven/Gradle) | _pending first local clone_ | Primary; walking-skeleton input (M1) | **Registered — build verification pending** |
| BM-02 | spring-petclinic-rest — vet clinic REST API | [spring-petclinic/spring-petclinic-rest](https://github.com/spring-petclinic/spring-petclinic-rest) | Maven | _pending clone_ | Diversity — multi-entity domain, MapStruct DTOs, OpenAPI contract (Apache-2.0) | **Candidate — build + scoring pending** |
| BM-03 | spring-boot-rest-jpa-h2 — minimal Gradle CRUD | [StaticNoiseLog/spring-boot-rest-jpa-h2](https://github.com/StaticNoiseLog/spring-boot-rest-jpa-h2) | **Gradle** | _pending clone_ | Diversity — Gradle build + Spring Data REST shape (license to verify) | **Candidate — license + build + scoring pending** |

> **Action — BM-01:** received (`CC-Test-Repo-1`, a single-module Spring Boot CRUD REST
> API). Next: clone + pin a commit, confirm it builds + starts (capture the green
> baseline), run the scoring rubric, and tag it as the Sprint 3 walking-skeleton input.
> A profile of its layers vs. our supported stereotypes is in the chat history (controller,
> service, repository, entity, dto, enum, exceptions, config).

> **Sprint 2 update (C2 — director decision: add 2 OSS services).** BM-02 and BM-03 are
> shortlisted to reach the ≥ 3 target and to satisfy the Sprint 2 exit gates that require
> ≥ 2 services (build-system detection, component classification, dependency graph). They
> are chosen for **diversity**: BM-02 adds a richer multi-entity domain + MapStruct + an
> OpenAPI contract; BM-03 adds **Gradle** (vs. BM-01/BM-02 Maven). Neither is build-verified
> yet — this environment has no Maven/Gradle — so both remain *candidates* until cloned,
> pinned, license-confirmed, built green, and scored with the rubric. Fallback if sourcing
> stalls: one curated synthetic Gradle fixture to keep the ≥ 2-service gate real.

## How to register a benchmark

1. Pin the repo at a specific commit (record the hash above).
2. Verify `build + start` and run its tests; note the green baseline.
3. Score it with the rubric; keep the set small and diverse.
4. Once the baseline pipeline exists (S5), capture its golden-master oracle + OpenAPI
   contract under `benchmarks/<ID>/oracle/` and wire it into the CI regression run.
