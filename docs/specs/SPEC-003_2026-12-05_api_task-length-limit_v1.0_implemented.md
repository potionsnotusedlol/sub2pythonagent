# SPEC-003: Task length limit of 500 characters

- **ID:** SPEC-003
- **Created:** 2026-12-05
- **Area:** api
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

The app refuses a task whose text is longer than 500 characters, both when it is added and when it is edited. Shorter tasks work as before.

## 2. Background

What the app does today:

- `POST /add` (`todo_add` in `app/main.py`) saves the submitted `task` as is. There is no length check.
- `POST /edit/{todo_id}` (`todo_edit`) also saves the submitted `task` as is.
- The `task` column (`app/models.py`) is `Text` with no length limit, so the database accepts any length.
- The UI has no length hint. The textarea on the list page and on the edit page accepts any amount of text.

## 3. Definitions

- **Length**: the number of Unicode characters in the submitted text, counted as Python's `len()` counts them. A Cyrillic letter counts as one character, an emoji as one.
- **Limit**: 500 characters. A task of exactly 500 characters is allowed. A task of 501 characters is refused.

## 4. Requirements

### R1. Refuse a long task on add

`POST /add` with a `task` longer than 500 characters is refused. The task is not saved, and the response is `400 Bad Request`.

The main page is shown again with the error text "Задача не может быть длиннее 500 символов" above the form, in the same way as the empty-task error. The text in the textarea is not kept.

### R2. Refuse a long task on edit

`POST /edit/{todo_id}` with a `task` longer than 500 characters is refused. The task is not changed, and the response is `400 Bad Request`.

The edit page is shown again with the same error text above the form, and the other fields keep the values the user submitted.

### R3. Existing long tasks are kept

Tasks longer than 500 characters that were saved before this change stay in the database and stay visible on the list page. They are not cut.

To change such a task, its text must be shortened to 500 characters or less. An edit that leaves the text unchanged and longer than 500 characters is refused by R2, so the tag or completion of an old long task cannot be changed without shortening its text.

### R4. Shorter tasks are unaffected

A task of 500 characters or fewer is saved and edited as before. Empty and whitespace-only tasks keep the behaviour of the empty-task check.

### R5. Limit is enforced on the server

The limit is checked by the server (`app/main.py`), not only in the browser. A `maxlength` attribute on the textarea may be added as a hint, but it is not the check.

## 5. Acceptance criteria

- [ ] `POST /add` with 500 characters returns `303` and saves the task.
- [ ] `POST /add` with 501 characters returns `400`, the list page shows the error text, and no row is added.
- [ ] `POST /edit/{id}` with 501 characters returns `400`, the edit page shows the error text, and the row is unchanged.
- [ ] `POST /edit/{id}` with 500 characters returns `303` and saves the change.
- [ ] A task saved as 600 characters before this change is still listed on `GET /`.
- [ ] Editing such a task without shortening its text returns `400`.
- [ ] Cyrillic text of 500 characters (more than 500 bytes in UTF-8) is accepted.
- [ ] `GET /` still returns `200` in all cases above.

## 6. Out of scope

- Limiting the length of `details`. The task that adds it is a separate spec.
- Truncating existing long tasks in the database.
- Limiting the length of the generated tasks from `POST /generate`. Their texts are short and fixed.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-05 | First version. |
