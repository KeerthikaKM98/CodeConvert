# ADR-0006: Java parsing via a JSON-emitting sidecar (JavaParser + SymbolSolver)

- **Status:** Accepted
- **Date:** 2026-06-18
- **Deciders:** Solutions Architecture (director checkpoint — Sprint 2 Wave 0)
- **Relates to:** ADR-0001 (hybrid engine, *type-resolved AST*), ADR-0002 (IR at the center); stories 3.1, 3.2

## Context

The converter is a Python package (`code-convertion`), but the highest-fidelity Java
parsing libraries — **JavaParser** and its **SymbolSolver** — run on the JVM. ADR-0001
commits us to a *type-resolved* AST (symbols, types, generics, inheritance resolved), not a
bare syntax tree, because every downstream stage (analyzer classification, IR lift, target
generation, equivalence testing) depends on resolved types. So the inbound stage must cross
a language boundary: a Python orchestrator has to drive JVM-grade Java analysis. How that
boundary is drawn is the pivotal Sprint 2 decision and is recorded here.

Three options were considered (full analysis in `Phase1_Sprint2_Execution_Plan.md` §3).

## Decision

We will run Java parsing as a **separate Java process (a "sidecar")** that resolves types
with **JavaParser + SymbolSolver** and emits a **versioned, type-resolved JSON envelope**
(`schemas/java_ast.schema.json`). The Python orchestrator invokes the sidecar as a
subprocess and consumes the JSON; the inbound Spring adapter then lifts that envelope into
the framework-agnostic IR (`ir.schema.json`). The sidecar ships as a **prebuilt shaded
fat-jar** (built in CI, pinned JDK) so neither Maven nor a network fetch is needed at run
time. The JSON envelope is the contract — versioned and schema-validated exactly like the IR.

This mirrors ADR-0002's adapter philosophy (the envelope is a stable, inspectable surface),
isolates JVM failures/OOM from the orchestrator, lets the Java side be unit-tested on its
own, and is content-hash cacheable.

## Spike evidence (Wave 0)

A zero-dependency spike (`java-sidecar/spike/JavaAstSpike.java`, run via JDK 11 single-file
launch) proved the **boundary** end-to-end against BM-01 (`spring-crud-api`): it parsed
**12 top-level types** and emitted an envelope that **validates against
`java_ast.schema.json`** (positive + 3 negative cases). Resolution worked without any
classpath for project and JDK symbols:

- `ResourceNotFoundException` → `extends java.lang.RuntimeException` (resolved).
- `DefaultProductService` → `implements com.example.catalog.product.ProductService` (resolved, FQN).
- `Product` entity fields resolved to FQNs (`java.util.UUID`, `java.math.BigDecimal`, `java.time.Instant`, `com.example.catalog.product.ProductStatus`, `int`).
- Generic arguments resolved even when the raw type was not: `JpaRepository<…Product, java.util.UUID>`.
- Enum constants extracted (`DRAFT, ACTIVE, DISCONTINUED`).

The spike also surfaced **two findings that directly justify the production choice**, not
just the boundary:

1. **Framework symbols need the dependency classpath.** Spring/Jakarta types resolved as
   `ERROR` (100 diagnostics) because no jars were on the classpath. → The production sidecar
   must resolve the benchmark's Maven/Gradle classpath and feed jars to SymbolSolver (a
   named Sprint 2 risk; story 3.1 owns it).
2. **A JDK-version-bound compiler is the wrong production resolver.** The DTOs are Java
   `record`s; the JDK-11 compiler API used by the spike cannot parse records, so they failed
   to compile. **JavaParser parses modern Java syntax independent of the running JVM** and is
   therefore the correct production resolver — the spike's own limitation is the argument for
   the decision.

## Consequences

- **Positive:** best-in-class type resolution; clean, versioned, testable boundary; JVM
  isolation; cache-friendly; the Python side stays pure-Python and fast.
- **Negative / costs:** two build toolchains (Maven/Gradle for the sidecar + uv for Python);
  JSON (de)serialization overhead; a JVM must be present in dev/CI; classpath resolution of
  the source project is required for full framework resolution.
- **Follow-ups:** (a) story 3.1 builds the production sidecar against this envelope and wires
  classpath resolution; (b) ship the shaded jar as a CI artifact + pin the JDK; (c)
  `java_ast_version` discipline mirrors `ir_version`; (d) the spike stays in-repo as the
  contract reference and a zero-dep smoke path.

## Alternatives considered

- **In-process JVM bridge (JPype / py4j) —** rejected: couples the JVM lifecycle into the
  Python process (a JVM crash takes down the orchestrator), brittle native/JDK packaging
  across dev and CI, painful cross-bridge debugging.
- **Pure-Python parser (javalang / tree-sitter-java) —** rejected: no real symbol/type
  resolution (javalang is syntactic; tree-sitter has no semantic model), which fails the
  type-resolved-AST bar in ADR-0001. Viable only as a trivial fallback.
- **JDK compiler API as the production resolver —** rejected: bound to the running JDK's
  language level (cannot parse newer syntax such as records on JDK 11), as the spike showed.
  Excellent for a zero-dependency spike; wrong for production.
