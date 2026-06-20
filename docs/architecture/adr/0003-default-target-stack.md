# ADR-0003: Default Python target stack for the MVP

- **Status:** Accepted
- **Date:** 2026-06-16
- **Deciders:** Solutions Architecture

## Context

The output stack is configurable (Explicit / Recommend / Auto), but Phase 1 needs a
small, vetted catalog to build generators against, and sensible defaults for Auto mode.

## Decision

For the MVP we will support and default to:

- **Web:** **FastAPI** (default for API services); **Flask** (lightweight/simple sync).
- **Validation/serialization:** **Pydantic v2**.
- **Persistence:** **SQLAlchemy 2.x** (+ **Alembic** migrations).
- **Tests:** **pytest**.
- **Packaging:** **uv** (`pyproject.toml`).

Django/DRF, Celery/messaging, and richer options are deferred to Phase 2. Auto-mode
heuristic for Phase 1: API-shaped service → FastAPI; small/simple sync service → Flask;
SQLAlchemy for persistence in both. Every run emits a Target Selection Decision Record.

## Consequences

- **Positive:** a focused catalog keeps the generator surface small and testable for
  the MVP; defaults match the 2026 ecosystem consensus.
- **Negative / costs:** apps that would fit Django (admin/ORM/server-rendered) are not
  well served until Phase 2; the decision record must make that limitation visible.
- **Follow-ups:** the catalog lives in `docs/library-equivalence-catalog.md` and is
  consumed by the selection engine (E7) and generators (E8).

## Alternatives considered

- **Django-first —** rejected for the MVP: heavier generator surface; most modern
  backend targets are API services that fit FastAPI.
- **Single fixed target —** rejected: contradicts the configurable-selection thesis.
