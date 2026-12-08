# SPEC-004: Async database access

- **ID:** SPEC-004
- **Created:** 2026-12-05
- **Area:** api
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

The server keeps answering while database work is in progress. A slow or busy database query delays only the request that made it, not every other request. Issue #24 describes the problem.

## 2. Background

What the app does today:

- The route handlers in `app/main.py` are declared `async def`, but they call a synchronous SQLAlchemy `Session` (`query`, `commit`, `delete`).
- The synchronous calls block the event loop. While one request waits for the database, FastAPI cannot serve any other request.
- `get_db` (`app/database.py`) is a synchronous generator, and the engine is a synchronous `create_engine` for SQLite.
- `init_db()` runs at import time in `app/main.py`, not at startup.
- Reproduced in issue #24: with 50 parallel `GET /` requests, the last responses arrive after about 90 seconds, and some return `500` when the connection pool is exhausted.

## 3. Definitions

- **Parallel requests**: requests sent at the same time, not one after another.
- **Blocked**: a request that receives no response because the server is busy with other work.

## 4. Requirements

### R1. Asynchronous database access

Every database call made by a route handler is asynchronous. The app uses an asynchronous SQLAlchemy engine with the `aiosqlite` driver for SQLite, and an asynchronous session per request.

### R2. Requests do not block each other

A request that makes no database call is not delayed by another request that is waiting for the database.

### R3. Startup creates the schema

Tables are created and missing columns are added when the app starts, through the application's startup hook. This replaces the import-time call. The result is the same as today: an empty `data/` folder gets the full schema, and an existing `todos` table gets the missing columns (SPEC-001, R6).

### R4. Behaviour does not change

All routes, status codes, redirects, messages, pagination and validation behave as they do now, as specified in SPEC-001, SPEC-002 and SPEC-003. Only the way the database is called changes.

### R5. Same database file

The database stays at `data/db.sqlite`, with the same schema. Existing data is kept without any conversion step.

## 5. Acceptance criteria

- [ ] 50 parallel `GET /` requests all return `200`, and all of them complete within 5 seconds.
- [ ] 30 parallel `POST /add` requests all return `303`, and 30 new rows exist afterwards, with no `500`.
- [ ] A mixed batch of 20 `GET /`, 20 `POST /add` and 20 `GET /edit/{id}` requests, sent at the same time, returns no `500`.
- [ ] The acceptance criteria of SPEC-001, SPEC-002 and SPEC-003 still pass.
- [ ] Startup on an empty `data/` folder and on a database created before SPEC-001 logs no errors, and the columns exist afterwards.
- [ ] `app/` contains no synchronous `Session` or `create_engine` calls.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `app/database.py`: `create_async_engine("sqlite+aiosqlite:///../data/db.sqlite")`, `async_sessionmaker` with `expire_on_commit=False`, and an async `get_db`.
- `app/main.py`: a `lifespan` function that awaits the schema setup, and `await` on every query and commit.
- `requirements.txt`: add `aiosqlite` at its latest release.

## 7. Out of scope

- Changing the database engine.
- A migration framework (Alembic).
- The other open bugs in issues #25 to #41, unless a listed requirement needs them.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-05 | First version. |
