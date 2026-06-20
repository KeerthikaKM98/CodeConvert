# Abstraction & Sensitivity Policy (v1 skeleton)

How sensitive material is detected, tokenized, stored, and re-injected. This policy is
enforced inside the trust boundary (ADR-0004). v1 (Phase 1) covers **secrets and PII
with faithful re-injection**; proprietary-logic black-boxing and hardened re-injection
are Phase 2. **The director approves this policy before E6 ships (Sprint 4).**

## 1. Sensitivity classes & default handling

| Class | Examples | Phase 1 handling |
|---|---|---|
| **Secrets & credentials** | API keys, passwords, tokens, connection strings, private keys, certs | Tokenize → vault → faithful re-inject (hardened in P2) |
| **Regulated / PII** | Personal data in seed data, fixtures, comments, sample payloads | Tokenize; synthetic substitute for tests |
| **Internal identifiers** | Internal hostnames, endpoints, account/tenant IDs | Tokenize |
| Proprietary business logic | Pricing/risk/decision algorithms tagged as IP | **P2** (contract stub + trusted-local route) |

In the IR, sensitive literals are represented as a `value` of `kind: "placeholder"`
with a `classification` of `secret` / `pii` / `internal_id` / `proprietary`
(see `schemas/ir.schema.json`).

## 2. Detection (layered, conservative — false negatives are the primary risk)

**Scan surface.** Detection runs over the **Java AST string/char literals**, the project's
**configuration & resources** (`src/main/resources/application.yml|.properties` and profile
variants), **`.env` / environment-variable defaults**, and build files. Because most Spring
secrets are *externalized* (`@Value` / `@ConfigurationProperties`), **AST-only scanning is
insufficient by design** — the config/resource surface is mandatory, not optional.

- **Secret scanning** — high-entropy + pattern detection (gitleaks / trufflehog /
  detect-secrets-style).
- **PII recognition** — NER + pattern recognizers (Presidio-style).
- **Proprietary-logic tagging (P2)** — developer annotations/markers, path/package
  policy (e.g. `com.acme.pricing.*` is IP), and locally-run classification.

Classification is conservative, reviewable by a human, and governed by allow/deny
policy (see §5).

## 3. Tokenization

- Sensitive literals → deterministic, **type-preserving placeholders** (structure,
  types, and control flow are unchanged downstream). Token format: `__<CLASS>_<NNN>__`
  (e.g. `__SECRET_001__`), keyed by content hash.
- The only artifact permitted to cross to less-trusted processing is the **sanitized
  artifact**: structure + neutral placeholders, no secrets/PII.

## 4. Secure vault & re-injection

- Encrypted-at-rest, access-controlled, **local-only** store of placeholder → original,
  short TTL, fully audited. Never leaves the trust boundary.
- **Faithful re-injection (P1):** restore original literals as-is.
- **Hardened re-injection (P2):** re-express secrets as secret-manager / env references.
- **Completeness is mandatory:** every placeholder must resolve; any unresolved
  placeholder is a **hard fail** and is never shipped. Covered by a re-injection
  completeness test and a leakage test in CI.

## 5. Routing & policy (allow/deny)

- **Fully-local mode:** nothing leaves; abstraction applied as defense-in-depth.
- **Split mode (default for hosted-LLM):** only the sanitized artifact may leave;
  secrets/PII never leave; proprietary logic → trusted-local route (P2).
- Allow/deny lists by path/package and by classification are configurable per org
  (schema for this config is defined alongside E6 in Sprint 4).

## 6. Phase 1 acceptance

- [ ] Seeded secrets and PII in a benchmark service are detected and tokenized.
- [ ] The sanitized artifact passes a leakage test (no secret/PII present).
- [ ] Faithful re-injection restores all placeholders; completeness check passes (100%).
- [ ] Director has reviewed and approved this policy.
