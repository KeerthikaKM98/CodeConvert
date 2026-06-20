# ADR-0007: The LLM logic path reads Java source from the IR (accepted seam)

- **Status:** Accepted
- **Date:** 2026-06-18
- **Deciders:** Solutions Architecture (Sprint 2.1 critique remediation — story R9)
- **Relates to:** ADR-0001 (hybrid engine), ADR-0002 (IR at the center); Hard rule 1; critique finding A1

## Context

Hard rule 1 and ADR-0002 state that source adapters only *write* IR and target generators
only *read* IR, so **no Java concept leaks into a Python generator**. The Sprint 2.1 critique
(`docs/SPRINT_2_1_CRITIQUE.md`, A1) observed that the IR's `behavior.source_excerpt` carries
**Java source text**, and the AST-grounded LLM translation stage (ADR-0001) reads it to
translate arbitrary business logic. So the LLM path, by design, sees Java — a real exception
to the clean "no Java in the generator" boundary that the deterministic path upholds.

## Decision

We **accept this as a bounded, conscious seam**, not a defect:

- The **deterministic generators** (structure, routing, models, DI, persistence scaffolding)
  remain strictly Java-free — they read only normalized IR fields. Hard rule 1 holds for them
  without exception.
- The **LLM logic path** is permitted to read `behavior.source_excerpt` (Java) from the IR,
  because faithful translation of arbitrary logic requires the original source for grounding
  (ADR-0001's anti-hallucination posture). This is the *only* place Java text is consumed
  downstream of the adapter, and it is confined to the constrained, content-hash-cached,
  equivalence-tested LLM surface.

The seam is therefore explicit, narrow, and isolated to the one stage whose correctness
depends on it.

## Consequences

- **Positive:** keeps the anti-hallucination guarantee real (the model grounds on actual
  source, not a lossy re-render); preserves the clean Java-free contract for the large
  deterministic surface; names the seam so it is reviewed, not smuggled.
- **Negative / costs:** the "framework-agnostic IR" claim has an asterisk — the logic path is
  source-language-aware; a second source language would widen this seam and must be
  re-evaluated (tracked as backlog **2.4**, Phase 2).
- **Follow-ups:** keep `source_excerpt` flowing only to the LLM path; never let a deterministic
  generator branch on it; revisit when a non-Java source adapter is proposed.

## Alternatives considered

- **Strip Java entirely from the IR (LLM reads only normalized behavior) —** rejected: a
  lossy normalization of arbitrary statements would force the model to translate from a
  degraded representation, raising hallucination risk — the exact failure ADR-0001 guards.
- **Pretend there is no seam —** rejected: leaving it undocumented invites a future
  deterministic generator to read `source_excerpt` and silently couple to Java.
