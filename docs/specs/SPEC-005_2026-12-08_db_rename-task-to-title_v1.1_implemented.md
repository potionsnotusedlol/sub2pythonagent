# SPEC-005: Rename the task field to title

- **ID:** SPEC-005
- **Created:** 2026-12-08
- **Area:** db
- **Version:** v1.1
- **Status:** implemented

## 1. Goal

The database column and the model attribute that hold a todo's text are named `title`, not `task`. The name then matches the content. The pages, the routes and the HTML form fields do not change, so users and `scripts/generate.sh` see no difference.

## 2. Background

What the app does today:

- The `Todo` model (`app/models.py`) has `task = Column(Text)`, so the `todos` table has a `task` column.
- `app/main.py` creates todos with `models.Todo(task=...)` and reads or writes `todo.task`. After a rejected save, the edit page is given a dictionary with a `task` key.
- The templates `index.html` and `edit.html` show `todo.task`.
- The add form, the edit form and `scripts/generate.sh` send the text in a form field named `task`.
- `init_db()` (`app/database.py`) runs at startup (SPEC-004, R3) and adds missing columns (SPEC-001, R6). It has no rename step, so an existing `task` column keeps that name.

## 3. Definitions

- **Column**: a column of the `todos` table in the database, and the `Todo` model attribute with the same name.
- **Form field**: an input name in an HTML form, as sent in a request body, for example `task` in `POST /add`. Form field names are part of the HTTP interface, not of the database.

## 4. Requirements

### R1. The table and the model use title

The column that holds a todo's text is named `title`, and the `Todo` model attribute is `title`. After startup, the `todos` table has no `task` column.

### R2. Existing data is renamed in place

When the app starts and the `todos` table has a `task` column but no `title` column, `task` is renamed to `title`. Every row keeps its `id`, text, `completed`, `tag`, `created_at` and `completed_at` values.

The rename is one-way for the app: code from before this spec cannot read the renamed table. To go back, restore a copy of `data/db.sqlite` that was made before the first start.

### R3. The rename runs once

The rename runs only when `task` exists and `title` does not. A restart after the rename changes nothing and logs no error. An empty `data/` folder gets a `title` column when the table is created, with no rename.

### R4. Older databases get every column

A database created before SPEC-001 has `id`, `task`, `completed` and `tag`. After startup it has `title` in place of `task`, plus `created_at` and `completed_at` (SPEC-001, R6). Its rows keep their values.

### R5. The HTTP interface does not change

- The form field `task` stays the name for the text in `POST /add`, `POST /edit/{todo_id}` and `scripts/generate.sh`.
- Validation (empty text, and the 500-character limit from SPEC-003), status codes, redirects and messages stay as they are.

### R6. Pages show the same text

The list page and the edit page show the same text for each todo as before. When an edit is rejected for length, the edit page shows the stored text, as it does now.

### R7. Same database file

The database stays at `data/db.sqlite`. The rename runs at startup without a manual step.

## 5. Acceptance criteria

Verify in Docker, with the run command from `CLAUDE.md` on a copy of `data/`, so the real database is not changed.

- [ ] On an empty `data/` folder, startup creates `todos` with a `title` column and no `task` column.
- [ ] On a database with the pre-SPEC-001 columns and some rows, startup renames `task` to `title`, adds `created_at` and `completed_at`, and every row keeps its text, `completed` and `tag`.
- [ ] On a database with the current columns (`id`, `task`, `completed`, `tag`, `created_at`, `completed_at`) and some rows, startup renames `task` to `title`, and every row keeps all its values, including the timestamps.
- [ ] A second startup on a renamed database logs no error and changes no rows.
- [ ] `POST /add` with `task=<text>` returns `303`, and the new text shows on the list page.
- [ ] `POST /edit/{id}` with `task=<text>` changes the text shown on the list page and on the edit page.
- [ ] `POST /edit/{id}` with more than 500 characters returns `400`, and the edit page shows the stored text.
- [ ] `scripts/generate.sh` adds a todo with the text `asdas`.
- [ ] The acceptance criteria of SPEC-001 to SPEC-004 still pass.
- [ ] `app/models.py` and `app/templates/` use `title`. In the templates, `task` appears only as the `name` of a form field or as a CSS class name.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `app/models.py`: `title = Column(Text)` replaces `task = Column(Text)`.
- `app/database.py`: a function `rename_task_column(connection)` reads the column names of `todos`, as `add_missing_columns` does. It runs `ALTER TABLE todos RENAME COLUMN task TO title` only when `task` exists and `title` does not. `init_db()` calls it after `create_all` and before `add_missing_columns`. `RENAME COLUMN` needs SQLite 3.25 or later, which the Python 3.12 image has.
- `app/main.py`: create todos with `title=`, and read and set `todo.title`. The parameter `task: str = Form(...)` stays. The dictionary for a rejected edit uses the key `title`.
- `app/templates/index.html` and `app/templates/edit.html`: show `todo.title`. The `name="task"` attributes stay.

## 7. Out of scope

- Renaming the form field `task` in the HTML forms, the routes or `scripts/generate.sh`. That changes the HTTP interface and needs its own spec.
- Changing labels or messages on the pages.
- The open bug [column migration keeps only the name and type](https://github.com/potionsnotusedlol/sub2pythonagent/issues/39), unless a requirement here needs it.
- The other columns: `completed`, `tag`, `created_at` and `completed_at`.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-08 | First version. |
| v1.1    | 2026-12-08 | Acceptance criterion allows the CSS class name `task` in the templates. Wording only. |
