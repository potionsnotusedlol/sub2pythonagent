# SPEC-006: Task details

- **ID:** SPEC-006
- **Created:** 2026-12-08
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

A task can have a longer free-text description, its details. The detail page, which is the edit page at `/edit/{id}`, shows the details in a second textarea under the title and saves them together with the title. The list page and the add form do not change.

## 2. Background

What the app does today:

- The `Todo` model (`app/models.py`) has `title`, `completed`, `tag`, `created_at` and `completed_at`. The title is the only text of a task.
- `init_db()` (`app/database.py`) adds the model columns that the `todos` table does not have yet, at every startup (SPEC-001, R6). An existing database gets a new column without a manual step, and the existing rows hold no value in it.
- The edit page (`app/templates/edit.html`) shows the title in one textarea named `task`. The list page links to it with "Редактировать".
- `POST /edit/{todo_id}` (`app/main.py`) saves the title, `completed` and `tag`. A title longer than 500 characters is rejected with status 400, and the edit page shows the stored text (SPEC-003).
- Jinja shows a missing value (`None`) as the text "None", so the template has to handle a task without details.

## 3. Definitions

- **Detail page**: the edit page, `GET /edit/{id}`, which shows one task for editing. It is the detailed view of a task.
- **Details**: free text that describes a task. It may be empty, may span several lines, and has no length limit.

## 4. Requirements

### R1. The table and the model have a details column

The `todos` table has a `details` column of type TEXT, and the `Todo` model has a `details` attribute. Startup adds the column to an existing database (SPEC-001, R6). Existing tasks have no details, so the column is NULL for them.

### R2. The detail page shows a details textarea

Below the title textarea, the detail page shows a second textarea named `details`, under the heading «Подробное описание», with the stored details. A task without details shows an empty textarea, not the text "None".

### R3. Saving the detail page saves the details

`POST /edit/{id}` accepts the form field `details` next to `task`.

- `details` is any text, including line breaks and characters such as `<` and `&`, and it may be empty. It is saved as sent. An empty field clears the details.
- If the request has no `details` field, the stored details stay as they are. A request with only `task`, `completed` and `tag` still works.
- Details have no length limit.

### R4. The title keeps its rules

The `task` field keeps its form name, its validation and its messages from SPEC-003, and the status codes and redirects of `POST /edit/{id}`.

### R5. A rejected save changes nothing

When the title is rejected for length, neither the title nor the details are saved. The edit page shows the stored title and the stored details.

### R6. The add form and the list page do not change

`POST /add` keeps its form and its fields. A new task has no details. The list page shows titles only, as now.

## 5. Acceptance criteria

Verify in Docker, with the run command from `CLAUDE.md` on a copy of `data/`, so the real database is not changed.

- [ ] On an empty `data/` folder, startup creates `todos` with a `details` column.
- [ ] On a database from SPEC-005 with some rows, startup adds `details`. Every row keeps its `title`, and `details` is NULL for every row.
- [ ] A second startup changes no rows and logs no error.
- [ ] The detail page `/edit/{id}` shows a textarea named `task` with the title, and a textarea named `details` with the details, under the heading «Подробное описание».
- [ ] A task without details shows an empty `details` textarea, not "None".
- [ ] `POST /edit/{id}` with `task=<title>` and `details=<text>` saves both. The list page shows the title, and the detail page shows both values.
- [ ] Details with line breaks and HTML characters, for example `<b>x</b>`, are saved as sent and shown as text, not as HTML.
- [ ] `POST /edit/{id}` with an empty `details` field clears the details.
- [ ] `POST /edit/{id}` without a `details` field keeps the stored details.
- [ ] `POST /edit/{id}` with more than 500 characters in `task` returns 400, saves neither field, and the detail page shows the stored title and details.
- [ ] `POST /add` with `task=<text>` returns 303, and the new task has no details.
- [ ] The list page shows the same titles as before and no details.
- [ ] `scripts/generate.sh` still adds a todo with the text `asdas`.
- [ ] The acceptance criteria of SPEC-001 to SPEC-005 still pass.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `app/models.py`: `details = Column(Text)`, nullable. `init_db()` needs no change, because `add_missing_columns` adds the column.
- `app/main.py`: `POST /edit/{todo_id}` takes `details: str = Form(None)`. When it is not `None`, the handler sets `todo.details`. The dictionary for a rejected edit gets the key `details` with the stored value.
- `app/templates/edit.html`: a `<textarea name="details" rows="10">` that shows `{{ todo.details or '' }}`. The browser drops one line break right after the opening `<textarea>` tag, so put one there. A text that starts with a line break then keeps it.

## 7. Out of scope

- Showing details on the list page.
- Setting details when a task is added.
- A length limit for details.
- Formatting such as Markdown or rich text.
- Searching in details.
- A check for an empty title on `POST /edit/{id}`. Today that route accepts an empty `task`, unlike `POST /add`. It is a separate change.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-08 | First version. |
