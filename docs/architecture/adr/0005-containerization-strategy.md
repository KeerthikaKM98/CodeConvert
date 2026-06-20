# ADR-0005: Containerization strategy (Docker)

- **Status:** Accepted
- **Date:** 2026-06-17
- **Deciders:** Solutions Architecture

## Context

The converter is Python-first (`uv`, ADR-0003), but it acquires heavy non-Python
dependencies as it grows: a **JDK + JavaParser** for Java parsing (Sprint 2), secret
scanners (gitleaks/trufflehog/detect-secrets) and Presidio for PII (Sprint 4), and
possibly a local LLM runtime (Sprint 5). Reproducing that toolchain by hand across dev
machines, CI, and customer environments is brittle.

Two further forces are specific to this platform:

- **Untrusted-code execution.** From Sprint 3 the pipeline builds/runs *arbitrary
  customer Java* to capture the baseline oracle, then builds/runs the *generated
  Python* for equivalence (master plan §12). That demands isolation, reproducibility,
  and disposability.
- **Trust boundary & distribution.** The converter must run inside the customer's
  CI / on-prem, including air-gapped operation in Phase 3 (ADR-0004). A container image
  is the natural unit for that and for a Docker-based GitHub Action.

Counterweight: Docker slows the pure-Python inner loop. For Sprint 1 (lint/type/test
only) `uv` is sufficient and faster, and on Windows dev a container adds friction.
Containerizing before the JVM dependency exists buys nothing.

## Decision

We will adopt Docker, **phased to when it earns its keep**:

- **Sprint 1 — none.** The `uv`-based gate is the dev and CI loop.
- **Sprint 2 — build/runtime image.** Introduce a **multi-stage image** pinning
  Python 3.12 + JDK (for JavaParser) + required CLI tools, with a dev-container option.
  CI uses this image or `setup-java` + `uv`.
- **Sprint 3+ — job isolation.** Execute **each conversion job in its own container**
  (the unit that builds/runs untrusted source and generated output).
- **Sprint 6 / Phase 3 — distribution.** Ship the GitHub Action as a **Docker
  container action**; the same image is the on-prem / air-gapped distribution unit.

**Image principles:** multi-stage with a small runtime layer; layer caching for
JDK/tool deps; **non-root** user; **no network by default** in job containers;
version-pinned base images; the container env stays in lockstep with `pyproject`/`uv`.

**Scope note.** This ADR governs containerizing the **converter platform**. The
Dockerfile the converter *emits for each converted Python project* is a separate
product deliverable (master plan §8, ADR-0003) and is unaffected by this decision.

## Consequences

- **Positive:** reproducible JDK+Python+tools runtime across dev/CI/customer; safe
  execution of untrusted code; clean air-gapped distribution and a self-contained
  GitHub Action; reinforces the ADR-0004 trust-boundary guarantee.
- **Negative / costs:** image build/maintenance overhead; larger artifacts (JDK +
  Python); volume-mount perf on Windows/macOS; a second environment to keep in sync
  with `pyproject`/`uv`.
- **Follow-ups:** write the Sprint 2 `Dockerfile` + `.dockerignore`; the JavaParser
  integration shape (in-process JVM bridge vs. sidecar — see ARCHITECTURE_BASELINE §6)
  interacts with image layout and should be decided alongside it; in Phase 3 evaluate
  stronger sandboxing (rootless, gVisor, micro-VMs/Firecracker) and a job-orchestration/
  queue layer for parallel large-repo runs.

## Alternatives considered

- **No containers (`uv` + `setup-java` everywhere) —** rejected beyond Sprint 1:
  doesn't isolate untrusted code, and reproducing the system toolchain across
  environments is brittle.
- **Containerize everything from Sprint 1 —** rejected: slows the pure-Python loop with
  no benefit before the JVM dependency exists.
- **Dev-container / Nix only, no runtime image —** rejected as the primary path: good
  for dev reproducibility but solves neither job isolation nor air-gapped distribution.
  A dev-container may complement the runtime image.
- **Heavier isolation now (micro-VMs / gVisor) —** deferred to Phase 3 hardening:
  overkill for the MVP and slower to iterate.
