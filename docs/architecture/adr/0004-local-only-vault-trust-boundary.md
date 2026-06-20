# ADR-0004: Local-only secure vault and a configurable trust boundary

- **Status:** Accepted
- **Date:** 2026-06-16
- **Deciders:** Solutions Architecture

## Context

Many organizations cannot allow proprietary source — secrets, regulated data, core
business logic — to traverse an external boundary such as a hosted LLM. The platform
must let enterprises use powerful (even hosted) conversion while provably keeping
sensitive material within their walls.

## Decision

We will detect and tokenize sensitive material **before** any untrusted processing,
hold the reversible placeholder → original mapping in a **secure, encrypted,
local-only vault** that never leaves the trust boundary, and **re-inject** inside the
boundary afterward (faithful or hardened). The trust boundary is **configurable**:

- **Fully-local mode** — all processing (incl. the LLM) runs on-prem; abstraction is
  still applied as defense-in-depth.
- **Split mode (default for hosted-LLM use)** — only sanitized structure may leave;
  flagged-proprietary logic is routed to a trusted-local path. Secrets and PII never
  leave in any mode.

Re-injection completeness is mandatory: any unresolved placeholder is a hard fail.

## Consequences

- **Positive:** enables hosted-LLM power without leaking IP; produces compliance
  evidence; the guarantee is enforceable (in-boundary classification + local vault +
  mandatory completeness + leakage tests).
- **Negative / costs:** the vault is sensitive infrastructure (encryption, access
  control, audit, short TTL); abstraction can reduce LLM context and must carry
  behavioral contracts to compensate.
- **Follow-ups:** Phase 1 covers secrets/PII + faithful re-injection (E6); proprietary-
  logic black-boxing, trusted-local routing, and hardened re-injection are Phase 2;
  enterprise vault integration is Phase 3.

## Alternatives considered

- **Send everything to a hosted LLM —** rejected: unacceptable IP/compliance risk.
- **Local-only with no abstraction —** rejected: no defense-in-depth, no compliance
  evidence, and blocks the (recommended) split mode.
