# SPEC-008: Reject an empty or whitespace-only task on edit

- **ID:** SPEC-008
- **Created:** 2026-12-08
- **Area:** api
- **Version:** v1.0
- **Status:** draft

## 1. Goal

`POST /edit/{todo_id}` refuses a task whose text is empty or contains only whitespace, the way `POST /add` already refuses a whitespace-only task. A refused edit changes nothing and shows the error on the edit page with status `400`. It does not save a blank title, and it does not answer with the framework's error.

## 2. Background

What the app does today:

- `POST /add` (`todo_add` in `app/main.py`) refuses a whitespace-only task. It shows the list page again with the error «Задача не может быть пустой» and answers `400`.
- `POST /edit/{todo_id}` (`todo_edit`) has no such check. A title made of spaces is saved as it is, so the row shows no text.
- The `task` field is declared as required (`Form(...)`). FastAPI 0.165.2, the version pinned in `requirements.txt`, treats an empty form field as missing and answers `422` before the route code runs. This applies to `POST /add` and `POST /edit/{todo_id}` alike, so the user sees the framework's error and not the error text.
- A task that is too long is refused on the edit page with status `400` and the error text, and the form shows the stored title (`todo_edit`, SPEC-003 R2).

## 3. Definitions

- **Blank task**: a `task` value that is empty or contains only whitespace. `task.strip()` gives an empty string.
- **Non-blank task**: any other value. It is saved exactly as submitted, including spaces at its ends.

## 4. Requirements

### R1. A blank title is refused on edit

`POST /edit/{todo_id}` with a blank `task` answers with status `400 Bad Request`. Nothing is saved: `title`, `details`, `completed`, `completed_at` and `tag` keep their stored values.

### R2. The edit page shows the error

The response is the edit page with the error text «Задача не может быть пустой» above the form. The page is shown the same way as for a task that is too long (SPEC-003 R2), with the same status code.

### R3. An empty field gets the same answer

A `task` field that is present but has no characters is a blank task. It gets the answer of R1 and R2, not the `422` response of FastAPI.

### R4. Other edits keep their behaviour

A non-blank task is saved as before. The status, tag and details are saved as before, and the length limit of SPEC-003 still applies. `POST /add` keeps its behaviour, including its existing check for a whitespace-only task.

## 5. Acceptance criteria

Verify in Docker, with the run command from `CLAUDE.md` on a copy of `data/`, so the real database is not changed.

- [ ] `POST /edit/{id}` with an empty `task` returns `400`, the edit page shows «Задача не может быть пустой», and the row is unchanged.
- [ ] `POST /edit/{id}` with a `task` of spaces only returns `400` with the same error, and the row is unchanged.
- [ ] `POST /edit/{id}` with a non-blank `task` returns `303` and saves the title as submitted.
- [ ] `POST /edit/{id}` with 501 characters still returns `400` with the length error (SPEC-003).
- [ ] `POST /add` with a whitespace-only `task` still returns `400` with the same error, and no row is added.
- [ ] `GET /` and `GET /edit/{id}` for an existing task still return `200`.
- [ ] The acceptance criteria of the specs marked `implemented` in `docs/specs/` still pass.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `app/main.py`, `todo_edit`: give `task` a default of an empty string (for example `Form("")`), so FastAPI passes an empty field to the route instead of answering `422`. Check `task.strip()` before the length check, and render the edit page with status `400` the same way the too-long branch does.
- Keep the error text in one constant next to `TASK_TOO_LONG_ERROR`, so `POST /add` and `POST /edit/{todo_id}` cannot drift apart.

## 7. Out of scope

- An empty `task` on `POST /add`. It also gets FastAPI's `422` for an empty field, because the same field is declared as required. This spec does not change it.
- A request with no `task` field at all.
- Editing a task that does not exist. The route still fails for it.
- Trimming the saved title. A non-blank title keeps its spaces (R4).
- The length limit (SPEC-003) and the `details` field (SPEC-006).

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-08 | First version. |
