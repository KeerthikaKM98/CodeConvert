# ADR-0001: Hybrid conversion engine (deterministic-first, LLM-second)

- **Status:** Accepted
- **Date:** 2026-06-16
- **Deciders:** Solutions Architecture

## Context

Java → Python is not a token-for-token transliteration; the languages and frameworks
diverge (checked exceptions, overloading, generics/erasure, annotation-driven
metaprogramming, thread-based concurrency). A purely rule-based transpiler is
predictable but brittle on arbitrary business logic. A purely LLM-based translator is
flexible but non-deterministic and hard to trust at enterprise scale.

## Decision

We will use a **hybrid engine**. A deterministic layer parses Java to a type-resolved
AST and lifts it into the IR; rule-based generators perform structural translation
(classes, signatures, routing, models, DI, config, persistence scaffolding). A
**constrained, AST-grounded LLM** translates only the business logic that resists
mechanical mapping, with deterministic settings, RAG grounding, and content-hash
caching. Every output passes a validation + self-repair loop and (from Sprint 5+)
behavioral equivalence testing.

## Consequences

- **Positive:** maximizes reproducibility and minimizes cost and hallucination;
  isolates non-determinism to a small, well-guarded surface.
- **Negative / costs:** two translation paths to build and maintain; need a clean
  hand-off boundary between rules and the LLM.
- **Follow-ups:** the IR must mark which units are rule-eligible vs. logic blocks;
  confidence scoring must record how each unit was produced.

## Alternatives considered

- **Pure rule-based transpiler —** rejected: brittle on real business logic.
- **Pure LLM translation —** rejected: non-deterministic, costly, hard to audit.
