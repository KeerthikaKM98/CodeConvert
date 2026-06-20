# Library-Equivalence Catalog (v1 skeleton)

A versioned mapping of Java capabilities/dependencies to vetted Python equivalents.
The selection engine (E7) and target generators (E8) consume this. v1 covers the MVP
catalog (ADR-0003); rows are added per phase. Unmapped dependencies must be **flagged**,
never guessed.

## Capability mapping (Phase 1 scope in **bold**)

| Capability | Java (typical) | Python target | Phase | Notes |
|---|---|---|---|---|
| REST / RPC API | Spring Web, JAX-RS | **FastAPI** / Flask | **P1** | FastAPI default; Flask for simple sync |
| Reactive / async API | Spring WebFlux | FastAPI (async) | P1/P2 | native async fit |
| MVC web app (views/admin) | Spring MVC + Thymeleaf | Django (+ DRF) | P2 | deferred |
| Persistence / ORM | JPA / Hibernate | **SQLAlchemy 2.x / SQLModel** | **P1** | Django ORM when target is Django (P2) |
| DB migrations | Flyway, Liquibase | **Alembic** | **P1** | matches chosen ORM |
| Dependency injection | Spring DI, CDI | **FastAPI `Depends`** / `dependency-injector` | **P1** | per web framework |
| Validation | Bean Validation | **Pydantic v2** | **P1** | default across targets |
| Background tasks / scheduling | `@Async`, `@Scheduled`, Quartz | Celery / APScheduler / ARQ | P2 | deferred |
| Messaging / streaming | Kafka, JMS, RabbitMQ | confluent-kafka/aiokafka, pika/aio-pika | P2/P3 | deferred |
| Security / auth | Spring Security | FastAPI security (OAuth2/JWT), Authlib | P2 | basic only in P1 |
| Configuration | Spring config/profiles | **pydantic-settings** + `.env` | **P1** | per web framework |
| HTTP client | RestTemplate, WebClient | httpx | P1/P2 | async-capable default |
| Testing | JUnit, Mockito, TestNG | **pytest** (+ `unittest.mock`) | **P1** | default across targets |
| Build / dependencies | Maven, Gradle | **uv** (`pyproject.toml`) | **P1** | JARs → wheels mapping grows over time |
| Logging | SLF4J / Logback | `logging` / structlog | P1/P2 | structlog for structured logs |
| JSON / serialization | Jackson | **Pydantic** / orjson | **P1** | orjson on hot paths |

## Dependency-level mappings (grow over time)

| Java artifact (groupId:artifactId) | Python package | Confidence | Notes |
|---|---|---|---|
| `org.springframework.boot:spring-boot-starter-web` | fastapi + uvicorn | high | API services |
| `org.springframework.boot:spring-boot-starter-data-jpa` | sqlalchemy + alembic | high | + driver |
| `org.springframework.boot:spring-boot-starter-validation` | pydantic | high | constraints → validators |
| `com.fasterxml.jackson.core:jackson-databind` | pydantic / orjson | high | models vs hot-path |
| `org.postgresql:postgresql` | psycopg[binary] | high | driver |
| `org.projectlombok:lombok` | (n/a — dataclasses/pydantic) | medium | code-gen, not a runtime dep |
| `<unmapped>` | — | — | **flag for human review; do not guess** |

> Maintenance: bump the catalog version when rows change; the selection engine pins to
> a catalog version for reproducible decision records.
