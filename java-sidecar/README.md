# Java parsing sidecar

The inbound stage of the converter needs a **type-resolved** Java AST (ADR-0001). The
best resolvers (JavaParser + SymbolSolver) run on the JVM, while the orchestrator is
Python — so per **ADR-0006** we cross that boundary with a *sidecar*: a Java process that
resolves types and emits a versioned JSON envelope (`../schemas/java_ast.schema.json`) that
Python consumes as a subprocess. The envelope — not the Java objects — is the contract.

```
Java sources ──▶ [ sidecar (JVM) ]──▶ java_ast.json ──▶ [ Python orchestrator ]──▶ IR
                  JavaParser+SymbolSolver   (schema-validated)   ingest/ + Spring adapter
```

## Layout

| Path | Role | Status |
|---|---|---|
| `spike/JavaAstSpike.java` | **Wave-0 spike.** Zero-dependency resolver using the JDK compiler/Tree API. Proves the boundary + envelope; runs anywhere with a JDK. | ✅ runnable |
| `spike/sample-output/spring_crud_api.java_ast.json` | Spike output for BM-01; validates against the schema. | ✅ evidence |
| `pom.xml` | **Production build.** JavaParser + SymbolSolver → shaded fat-jar. | ⏳ story 3.1 |
| `src/main/java/.../JavaAstParser.java` | Production resolver (same envelope). | ⏳ story 3.1 |

## Run the spike (no Maven, no network)

```bash
# JDK 11+ on PATH; single-file source launch (JEP 330)
java java-sidecar/spike/JavaAstSpike.java <source-root> out.java_ast.json
```

It walks `**/src/main/java/**`, resolves what it can, and writes the envelope. Project and
JDK types resolve with no classpath; framework types (Spring/Jakarta) and Java-14+ syntax
(records) are recorded in `diagnostics` — see ADR-0006 for why that is expected and why
production uses JavaParser instead of the JDK compiler.

## Production sidecar (story 3.1)

1. Implement `JavaAstParser` with JavaParser + `JavaSymbolSolver`, configured with a
   `TypeSolver` over the JDK, the source roots, **and the source project's resolved
   dependency jars** (Maven/Gradle) so Spring/Jakarta symbols resolve.
2. Build a shaded fat-jar (`mvn -q -DskipTests package`); publish it as a CI artifact and
   pin the JDK via a toolchain so run time needs neither Maven nor network.
3. Emit the same `java_ast.schema.json` envelope; bump `java_ast_version` on any change.
4. The Python wrapper (`src/code_convertion/ingest/java_ast.py`) already shells out and
   validates — point it at the jar.
