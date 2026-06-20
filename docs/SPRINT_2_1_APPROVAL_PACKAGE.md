# Sprint 2.1 — Contract-Change Approval Package

> **STATUS: AWAITING DIRECTOR APPROVAL — NOT YET APPLIED.**
> Per CLAUDE.md §12, changes to the IR contract, the `java_ast` envelope, or the trust-boundary
> policy are human-in-the-loop checkpoints. The deltas below are the *proposed* shapes for stories
> **R4, R5, R6, R7** (`../Phase1_Sprint2.1_Execution_Plan.md` §3), expressed as concrete before→after
> diffs so you can approve against real schema, not prose. On approval they are applied in Wave 3
> with samples + schema tests in lockstep (DoD), then EX-2.1 re-critiques.

**IR lifecycle note.** The IR and `java_ast` schemas have **no consumer yet** (no adapter writes the
IR; no generator reads it; the envelope is still `v0`). Per Hard rule 1 (IR lifecycle), this is
**authoring-phase iteration** — no version bump or change-ADR is required; the schema + its
`schemas/examples/` sample are the live deliverable and move together. ADR-0007 already records the
one accepted seam (Java in the IR for the LLM path).

Approve per-item (✅/✏️/❌). Each item is independently applicable.

---

## R4 — IR + envelope schema hardening  ·  closes m7 (schema), n1, n5

### R4.1 — Type the IR `diagnostics` array (n1)

A fail-loud system should not carry untyped failure records. Mirror the envelope's typed
`diagnostic` (and add pipeline-stage provenance).

**File:** `schemas/ir.schema.json`

```jsonc
// Current (top-level properties):
"diagnostics": { "type": "array", "items": { "type": "object" } }

// Proposed:
"diagnostics": { "type": "array", "items": { "$ref": "#/$defs/diagnostic" } }
```

```jsonc
// Proposed — add to $defs:
"diagnostic": {
  "type": "object",
  "additionalProperties": false,
  "required": ["severity", "message"],
  "properties": {
    "severity": { "enum": ["error", "warning", "info"] },
    "code":     { "type": ["string", "null"] },
    "message":  { "type": "string" },
    "stage":    { "type": "string" },     // which pipeline stage emitted it
    "node_path":{ "type": "string" }      // IR location, e.g. modules/0/classes/2/methods/1
  }
}
```

### R4.2 — Represent nested/inner types end-to-end (m7, schema half)

**File:** `schemas/ir.schema.json` — add to `$defs/clazz.properties`:

```jsonc
"nested_classes": { "type": "array", "items": { "$ref": "#/$defs/clazz" } }
```

**File:** `schemas/java_ast.schema.json` — add to `$defs/type.properties`:

```jsonc
"nested_types": { "type": "array", "items": { "$ref": "#/$defs/type" } }
```

*(Spike + production capture of nested types is R5 / backlog 3.1b respectively.)*

### R4.3 — Reject an empty conversion (n5)

**File:** `schemas/ir.schema.json`

```jsonc
// Current:
"modules": { "type": "array", "items": { "$ref": "#/$defs/module" } }

// Proposed:
"modules": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/module" } }
```

**Ripple:** none to the sample (it has one module). New `tests/`: an empty-`modules` doc is rejected;
a typed-diagnostic sample validates; a nested-class sample validates.

---

## R5 — Envelope carries source provenance  ·  closes M1 (2.1 half), m7 (spike half)

**The gap:** the envelope is signature-only — no method body, no source position — so the IR's
`behavior.source_excerpt`/`statements` and the AST-grounded LLM path (ADR-0001) have nothing to
ground on. Add source spans + raw body text to the envelope contract now, before story 3.1 builds
the production sidecar against it.

**File:** `schemas/java_ast.schema.json`

```jsonc
// Proposed — add to $defs:
"sourceSpan": {
  "type": "object",
  "additionalProperties": false,
  "required": ["file", "start_line", "end_line"],
  "properties": {
    "file":       { "type": "string" },
    "start_line": { "type": "integer", "minimum": 1 },
    "start_col":  { "type": "integer", "minimum": 0 },
    "end_line":   { "type": "integer", "minimum": 1 },
    "end_col":    { "type": "integer", "minimum": 0 }
  }
}
```

```jsonc
// Proposed — add to $defs/method.properties:
"source_span": { "$ref": "#/$defs/sourceSpan" },
"body_source": { "type": ["string", "null"] }   // raw body text, null for abstract/interface methods
```

**Spike work (this sprint, R5):** `JavaAstSpike.java` fills `source_span` from
`Trees.getSourcePositions()` + the compilation-unit `LineMap`, and slices `body_source` from the
source text; regenerate `spike/sample-output/spring_crud_api.java_ast.json`. **Production population**
by JavaParser is backlog **3.1b** (S2).

**Ripple:** committed envelope sample regenerated; `test_java_ast_ingest` asserts a non-empty
`body_source` + `source_span` for a known method.

---

## R6 — IR provenance + routing contract  ·  closes M3 (schema), m4, m5 (2.1 half)

### R6.1 — Provenance + rule-eligibility (M3) — fulfils an ADR-0001 follow-up

**File:** `schemas/ir.schema.json` — add to `$defs/method.properties`:

```jsonc
"provenance":    { "anyOf": [ { "enum": ["rule", "llm", "todo"] }, { "type": "null" } ] },
"rule_eligible": { "type": "boolean" }
```

*Optional (recommended):* add the same `provenance` to `$defs/statement` so a partly-rule /
partly-LLM method records per-statement origin. Population/enforcement is backlog **9.5** (S5).

### R6.2 — `route` is the derived authoritative projection (m4)

Two sources of truth today: raw `@RequestMapping`/`@GetMapping` annotations **and** a composed
`route.path`. **Decision to confirm:** keep the raw annotations on the method for traceability, but
declare `route` **authoritative** — deterministic generators MUST read `route`, never re-derive from
annotations. Encode this in the schema `description` and as a one-line Hard-rule note in `CLAUDE.md`.

> ❓ **Director choice:** (a) keep raw annotations + `route` authoritative *(recommended)*, or
> (b) drop routing annotations from the IR once lifted into `route`.

### R6.3 — Type the route parameters (m5, 2.1 half)

**File:** `schemas/ir.schema.json`

```jsonc
// Current (in $defs/route):
"path_variables": { "type": "array", "items": { "type": "string" } },
"query_params":   { "type": "array", "items": { "type": "string" } },

// Proposed:
"path_variables": { "type": "array", "items": { "$ref": "#/$defs/routeParam" } },
"query_params":   { "type": "array", "items": { "$ref": "#/$defs/routeParam" } },
```

```jsonc
// Proposed — add to $defs:
"routeParam": {
  "type": "object",
  "additionalProperties": false,
  "required": ["name", "type"],
  "properties": {
    "name":     { "type": "string" },
    "type":     { "$ref": "#/$defs/typeRef" },
    "required": { "type": "boolean" },
    "default":  { "anyOf": [ { "$ref": "#/$defs/value" }, { "type": "null" } ] }
  }
}
```

Generator-driven refinement to exact FastAPI needs is backlog **8.6** (S5).

**Ripple (sample):** `schemas/examples/greeting_service.ir.json`

```jsonc
// Current:
"path_variables": ["name"],

// Proposed:
"path_variables": [ { "name": "name", "type": { "name": "String" }, "required": true } ],
```

---

## R7 — Correct the secret model: fixture + scan surface  ·  closes M2 (2.1 half)

### R7.1 — Fix the impossible Spring construct in the fixture

`apiKey` is currently `@Value` + `final` + a placeholder **literal initializer** — which cannot occur
in Spring (`@Value` field injection is reflective, post-construction, and never targets a `final`
field; the secret lives in config, not a Java literal). Model the externalized injection faithfully,
and move the placeholder demonstration to a genuine in-source literal.

**File:** `schemas/examples/greeting_service.ir.json`

```jsonc
// Current (GreetingService.fields[1]):
{
  "name": "apiKey",
  "type": { "name": "String" },
  "modifiers": ["private", "final"],
  "annotations": [ { "name": "Value", "attributes": { "value": "${greeting.api-key}" } } ],
  "initializer": { "kind": "placeholder", "token": "__SECRET_001__",
                   "value_type": "String", "classification": "secret" }
}

// Proposed — (a) faithful @Value injection (no source literal; detected over config, story 6.7):
{
  "name": "apiKey",
  "type": { "name": "String" },
  "modifiers": ["private"],
  "annotations": [ { "name": "Value", "attributes": { "value": "${greeting.api-key}" } } ],
  "initializer": null
}

// Proposed — (b) a real in-source literal secret that the placeholder/vault path actually targets:
{
  "name": "LEGACY_TOKEN",
  "type": { "name": "String" },
  "modifiers": ["private", "static", "final"],
  "initializer": { "kind": "placeholder", "token": "__SECRET_001__",
                   "value_type": "String", "classification": "secret" }
}
```

This keeps the vault/placeholder mechanism exercised (the hardcoded literal) while modeling the
dominant real case (externalized `@Value`) correctly — and motivates R7.2.

### R7.2 — Make the scan surface explicit in policy

**File:** `docs/abstraction-policy.md` — add at the top of §2 (Detection):

> **Scan surface.** Detection runs over the **Java AST string/char literals**, the project's
> **configuration & resources** (`src/main/resources/application.yml|.properties` and profile
> variants), **`.env` / environment-variable defaults**, and build files. Because most Spring
> secrets are *externalized* (`@Value` / `@ConfigurationProperties`), **AST-only scanning is
> insufficient by design** — the config/resource surface is mandatory, not optional.

Detector implementation over config/resources + the IR representation of externalized-config secrets
is backlog **6.7** (S4 / E6).

---

## Approval checklist

| Item | Change | Surface | Approve |
|---|---|---|---|
| R4.1 | Typed IR `diagnostics` | IR schema | ☐ |
| R4.2 | Nested types (IR `clazz` + envelope `type`) | IR + envelope | ☐ |
| R4.3 | `modules` `minItems: 1` | IR schema | ☐ |
| R5 | Envelope `source_span` + `body_source` (+ spike fills them) | envelope + spike | ☐ |
| R6.1 | IR `provenance` + `rule_eligible` | IR schema | ☐ |
| R6.2 | `route` authoritative; keep vs. drop raw annotations *(choose)* | IR + CLAUDE.md | ☐ (a) / ☐ (b) |
| R6.3 | Typed `routeParam` for path/query params | IR schema + sample | ☐ |
| R7.1 | Fix `apiKey` fixture; add real literal-secret field | IR sample | ☐ |
| R7.2 | Scan-surface statement in abstraction policy | policy doc | ☐ |

**On approval:** apply in Wave 3, regenerate the IR + envelope samples, update schema tests, add the
`route`-authoritative note to `CLAUDE.md`, then run EX-2.1 (full gate on 3.11+3.12 incl. the Java job,
then re-critique to the "nothing new" exit) and resume Sprint 2 Wave 1.

**If rejected/deferred:** the corresponding finding stays open in `SPRINT_2_1_CRITIQUE.md` and is
re-tagged to a later sprint in `Phase1_Sprint_Backlog.xlsx`.
