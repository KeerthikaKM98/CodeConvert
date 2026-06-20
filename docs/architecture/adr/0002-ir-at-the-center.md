# ADR-0002: A framework-agnostic IR at the center

- **Status:** Accepted
- **Date:** 2026-06-16
- **Deciders:** Solutions Architecture

## Context

We could translate Java text directly into Python text. But the programme needs
intelligent target selection, privacy abstraction, equivalence testing, and an
eventual reverse direction (Python → Java). Direct text translation couples every
source to every target (N×M) and gives the cross-cutting layers no stable surface to
operate on.

## Decision

We will center the architecture on a **framework- and language-agnostic Intermediate
Representation (IR)**, defined by a versioned JSON Schema (`schemas/ir.schema.json`).
Each language/framework participates via two pluggable components: an **inbound
adapter** (Framework → IR) and an **outbound generator** (IR → Framework). Abstraction,
target selection, and testing all operate on the IR.

## Consequences

- **Positive:** decouples sources from targets (N+M, not N×M); gives abstraction,
  selection, and testing a stable, inspectable surface; makes added frameworks/
  languages and the reverse direction an adapter exercise, not a re-architecture.
- **Negative / costs:** the IR is now a hard contract; schema changes ripple and must
  be versioned and migrated carefully; some fidelity must be modeled explicitly.
- **Follow-ups:** strict schema validation in the gate; `ir_version` discipline;
  sample fixtures kept in lockstep with the schema.

## Alternatives considered

- **Direct Java-text → Python-text translation —** rejected: N×M coupling; no stable
  surface for abstraction/selection/testing; blocks bidirectionality.
- **Reuse an existing compiler IR (e.g., LLVM) —** rejected: too low-level for
  framework-aware, idiomatic source-to-source translation.
