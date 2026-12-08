# SPEC-002: Deleting a missing task returns 404

- **ID:** SPEC-002
- **Created:** 2026-11-26
- **Area:** api
- **Version:** v2.0
- **Status:** draft

## 1. Goal

Requesting deletion of a task that does not exist gets a `404 Not Found` answer instead of a server error. Deleting an existing task works as before.

## 2. Background

What the app does today:

- `GET /delete/{todo_id}` (`todo_delete` in `app/main.py`) looks up the task with `query(...).first()`. If no task has that id, the result is `None`.
- The code then calls `database.delete(None)` and `database.commit()` without checking the result. SQLAlchemy raises `UnmappedInstanceError`, and the server returns `500 Internal Server Error`.
- Reproduced in Docker: `GET /delete/9999` on a database with no task 9999 returns 500. The process keeps running, and the list page still loads.

The same pattern exists in other routes. `todo_get` (`GET /edit/{todo_id}`) and `todo_edit` (`POST /edit/{todo_id}`) also use `.first()` without a check. They are out of scope here and need their own spec.

## 3. Definitions

- **Missing task**: no row in `todos` has the `id` given in the URL.

## 4. Requirements

### R1. Missing task gets 404

If `GET /delete/{todo_id}` names a missing task, the server responds `404 Not Found`. The response body is FastAPI's standard error JSON, with `detail` set to `"Task not found"`.

The request does not raise an unhandled exception, and the server logs no traceback for it.

### R2. Existing task is deleted as before

If the task exists, it is deleted and the response is the same as today: a redirect with `303 See Other` to the list page (`/`).

### R3. Missing task changes nothing

When the task is missing, the database is not modified: no row is deleted and no other row changes.

## 5. Acceptance criteria

- [ ] `GET /delete/{id}` for an id with no row returns `404` with `detail` `"Task not found"`.
- [ ] No traceback is logged for a missing id.
- [ ] `GET /delete/{id}` for an existing id deletes that task and returns `303` to `/`.
- [ ] After a request for a missing id, the number of rows in `todos` is the same as before.
- [ ] `GET /` still returns `200` after both cases.

## 6. Out of scope

- `GET /edit/{todo_id}` and `POST /edit/{todo_id}` with a missing id. They also fail with a server error and need their own spec.
- Showing the error on a page. A plain 404 response is enough for this spec.
- `POST /delete-page`. It filters by id and does not fail on missing ids.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-11-26 | First version. |
| v2.0    | 2026-12-08 | Deleting moves from `GET` to `POST /delete/{todo_id}`. `GET` no longer deletes and returns `405`. |
