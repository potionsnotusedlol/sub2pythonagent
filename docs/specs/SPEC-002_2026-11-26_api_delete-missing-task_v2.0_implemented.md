# SPEC-002: Deleting a missing task returns 404

- **ID:** SPEC-002
- **Created:** 2026-11-26
- **Area:** api
- **Version:** v2.0
- **Status:** implemented

## 1. Goal

Deleting a task is a `POST` request to `/delete/{todo_id}`, not a `GET` request, because a `GET` request must not change data. A `POST` request that names a task that does not exist gets a `404 Not Found` answer instead of a server error. Deleting an existing task still redirects to the list page.

## 2. Background

What the app does today:

- The delete link on the list page (`app/templates/index.html`) is a plain link, so the browser sends `GET /delete/{todo_id}`.
- `todo_delete` (`app/main.py`) deletes the task and returns `303` to `/`. If no task has that id, it returns `404` with `detail` `"Task not found"`, as specified in v1.0.

A `GET` request that deletes data breaks the rule that `GET` is safe. Browsers may prefetch links, crawlers follow them, and an `<img>` tag on another page can trigger one. Any of these deletes a task that the user did not ask to delete.

The same missing-task pattern exists in other routes. `todo_get` (`GET /edit/{todo_id}`) and `todo_edit` (`POST /edit/{todo_id}`) also use `.first()` without a check. They are out of scope here and need their own spec.

## 3. Definitions

- **Missing task**: no row in `todos` has the `id` given in the URL.

## 4. Requirements

### R1. Delete is a POST

Deleting a task is a `POST` request to `/delete/{todo_id}`. The delete control on the list page is a form that sends this request, not a link.

### R2. GET does not delete

A `GET` request to `/delete/{todo_id}` changes nothing, whether the task exists or not. The server answers it with `405 Method Not Allowed`.

### R3. Missing task gets 404

If `POST /delete/{todo_id}` names a missing task, the server responds `404 Not Found`. The response body is FastAPI's standard error JSON, with `detail` set to `"Task not found"`.

The request does not raise an unhandled exception, and the server logs no traceback for it.

### R4. Existing task is deleted

If `POST /delete/{todo_id}` names an existing task, the task is deleted and the response is a redirect with `303 See Other` to the list page (`/`).

### R5. Missing task changes nothing

When the task is missing, the database is not modified: no row is deleted and no other row changes.

## 5. Acceptance criteria

- [ ] `POST /delete/{id}` for an id with no row returns `404` with `detail` `"Task not found"`.
- [ ] No traceback is logged for a missing id.
- [ ] After that request, the number of rows in `todos` is the same as before.
- [ ] `POST /delete/{id}` for an existing id deletes that task and returns `303` to `/`.
- [ ] `GET /delete/{id}` for an existing id returns `405`, and the task is still on the list page.
- [ ] `GET /delete/{id}` for a missing id returns `405`, and the number of rows in `todos` does not change.
- [ ] The list page has a `POST` form to `/delete/{id}` for each task, and no link to `/delete/...`.
- [ ] `GET /` still returns `200` after these requests.

## 6. Out of scope

- `GET /edit/{todo_id}` and `POST /edit/{todo_id}` with a missing id. They also fail with a server error and need their own spec.
- Showing the error on a page. A plain 404 response is enough for this spec.
- `POST /delete-page`. It filters by id and does not fail on missing ids.
- Other route names (`/add`, `/edit/{id}`, `/generate`, `/delete-page`). A resource-style API, for example `/todos`, needs its own spec.
- Ids too large for the database (the `OverflowError` bug listed in `README.md`).

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-11-26 | First version. |
| v2.0    | 2026-12-08 | Deleting moves from `GET` to `POST /delete/{todo_id}`. `GET` no longer deletes and returns `405`. |
