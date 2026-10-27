# SPEC-001: Task creation and completion times

- **ID:** SPEC-001
- **Created:** 2026-10-27
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

The task list shows when each task was created and, for a completed task, when it was completed. Times are shown in the viewer's local timezone.

## 2. Background

What the app does today:

- The `Todo` model (`app/models.py`) has `id`, `task`, `completed` and `tag`. It records no times.
- Tasks are created in `app/main.py` by `todo_add` (`POST /add`, one task) and `todo_generate` (`POST /generate`, ten random tasks).
- A task's completion changes only in `todo_edit` (`POST /edit/{todo_id}`), from the "Выполнено?" checkbox on `edit.html`.
- `home` (`GET /`) renders the list page, `index.html`: five tasks per page by default, newest first.
- The database is SQLite at `data/db.sqlite`. `init_db()` (`app/database.py`) calls `Base.metadata.create_all()`, which creates missing tables but never adds columns to a table that already exists. Existing databases already have a `todos` table.
- The app runs in Docker, whose clock is UTC. Viewers can be in any timezone; the project's own commits are in UTC+3.

## 3. Definitions

- **Creation time**: the moment a task is first saved, by `POST /add` or `POST /generate`.
- **Completion time**: the moment of the save on which the task's "Выполнено?" changed from unchecked to checked.

## 4. Requirements

### R1. Record the creation time

Every new task stores its creation time in UTC, set by the server when the row is inserted. This applies to both `POST /add` and `POST /generate`. Later edits to the text, tag or completion never change it.

### R2. Record the completion time

On `POST /edit/{todo_id}`, the submitted "Выполнено?" value is compared with the stored one:

| Stored        | Submitted     | Completion time             |
|---------------|---------------|-----------------------------|
| not completed | completed     | set to the current UTC time |
| completed     | completed     | unchanged                   |
| completed     | not completed | cleared                     |
| not completed | not completed | stays empty                 |

### R3. Show the times on the list page

Under each task's text on the list page (`GET /`), a smaller, muted line shows the times:

- Every task: `Создано: 27.10.2026, 13:15`
- A completed task also gets, on the same line: `· Выполнено: 27.10.2026, 14:02`
- A task that isn't completed shows no completion part.

The format is `ДД.ММ.ГГГГ, ЧЧ:ММ`: 24-hour, with leading zeros on days, months, hours and minutes.

Everything else on the page stays as it is: the strike-through on completed tasks, the "Редактировать" and "Удалить" links on the right, pagination and the "Удалить все задачи на странице" form.

```
Оплатить счета                         Редактировать Удалить
Создано: 27.10.2026, 13:15

Сходить в спортзал  (struck through)   Редактировать Удалить
Создано: 27.10.2026, 13:15 · Выполнено: 27.10.2026, 14:02
```

### R4. Show times in the viewer's local timezone

Times are stored in UTC and shown in the timezone of the browser that views the page. This was chosen over a fixed UTC+3 offset, which is wrong for viewers elsewhere, and over plain UTC, which is three hours off for the project's own timezone.

- The server renders each time as a `<time>` element. Its `datetime` attribute is the UTC time in ISO 8601 with whole seconds and a `Z` suffix; its text is the same time in UTC:

  ```html
  <time datetime="2026-10-27T10:15:00Z">27.10.2026, 10:15 UTC</time>
  ```

  Whole seconds, because JavaScript's standard date format stops at milliseconds; microseconds would rely on browser-specific parsing.
- A short script at the end of `base.html` replaces the text of every `time[datetime]` element with the local time, formatted with `toLocaleString("ru-RU", {day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit"})`. In UTC+3, the example above becomes `27.10.2026, 13:15`. The locale is fixed to `ru-RU` to match the interface; only the timezone comes from the browser.
- If JavaScript is off, the UTC text stays, so the time is still correct, just in UTC.

### R5. Tasks without a recorded time

Tasks created before this feature have no creation time, and tasks completed before it have no completion time. The page shows `—` in place of a missing time: `Создано: —`, `· Выполнено: —`. Missing times are not backfilled, because any invented time would be wrong. A task completed before this feature keeps `Выполнено: —` until it is unmarked and marked again.

### R6. Keep existing databases working

On startup, if the `todos` table is missing the new columns, the app adds them. Existing tasks keep their text, completion state and tag. A new database gets the columns when the table is created. Further restarts change nothing.

## 5. Design

### 5.1 Data model (`app/models.py`)

Two nullable columns on `Todo`:

| Column         | Type       | Null | Default                   | Written by       |
|----------------|------------|------|---------------------------|------------------|
| `created_at`   | `DateTime` | yes  | `utc_now()` (Python side) | insert (R1)      |
| `completed_at` | `DateTime` | yes  | none (`NULL`)             | `todo_edit` (R2) |

- Both are nullable because rows from before this change have no values (R5).
- SQLite has no timezone-aware datetime type, and SQLAlchemy's SQLite `DateTime` drops `tzinfo` without converting to UTC first. So values must already be in UTC when stored, and they're kept as naive datetimes that always mean UTC.
- A helper `utc_now()` returns `datetime.now(timezone.utc).replace(tzinfo=None)`. It avoids `datetime.utcnow()`, which is deprecated since Python 3.12.
- The default is set in Python rather than with `server_default`, so new and migrated tables behave the same (see 5.2).

### 5.2 Migration (`app/database.py`)

After `create_all()`, `init_db()` adds any `Todo` column missing from an existing table:

1. Read the existing columns with `sqlalchemy.inspect(ENGINE).get_columns("todos")`.
2. For each model column not in that list, run `ALTER TABLE todos ADD COLUMN <name> DATETIME`.

- It's idempotent: on a migrated or new database there's nothing to add.
- The added columns have no database default. SQLite's `ADD COLUMN` rejects non-constant defaults such as `CURRENT_TIMESTAMP` on a table that already has rows, and existing rows should stay `NULL` anyway (R5).
- It's backward compatible: code from before this change ignores the extra columns, so switching branches is safe.
- Alembic isn't added; one additive change doesn't need a migration framework.

### 5.3 Completion time (`app/main.py`, `todo_edit`)

Compare with the stored value before overwriting `todo.completed`:

```python
if completed and not todo.completed:
    todo.completed_at = models.utc_now()
elif not completed:
    todo.completed_at = None
todo.completed = completed
```

`todo_add` and `todo_generate` need no change: the column default sets `created_at` on insert.

### 5.4 Templates and styles

- `app/templates/index.html`:
  - Wrap the task text and a new `<div class="task-times">` in one element, so the `.task` flex row keeps the text on the left and the links on the right.
  - A Jinja macro takes a datetime and renders the `<time>` element from R4, or `—` when the value is `None`.
- `app/templates/base.html`: the local-time script from R4, at the end of `<body>`.
- `app/static/css/main.css`: `.task-times` with `font-size: 12px` and `color: #777`.

### 5.5 Files to change

`app/models.py`, `app/database.py`, `app/main.py`, `app/templates/index.html`, `app/templates/base.html` and `app/static/css/main.css`.

No new dependencies (`requirements.txt` is unchanged), and no changes to the `Dockerfile` or the run command.

## 6. Out of scope

- Showing or editing times on the edit page.
- Sorting or filtering tasks by time.
- Durations, such as "completed in 2 hours".
- Backfilling times for existing tasks.
- A timezone setting: the browser decides.

## 7. Acceptance criteria

Verify in Docker with the run command from `CLAUDE.md`. To keep test tasks out of the real list, run a second container on another port with a copy of `data/`. Make the copy before the new code is in place: a running container started with `--reload` migrates its mounted database as soon as the new code loads.

- **AC1** Starting on a database from before this change logs no errors. `todos` then has `created_at` and `completed_at`, and the existing tasks are still listed, with `Создано: —`.
- **AC2** Adding a task with "Добавить" lists it with `Создано:` and the current time.
- **AC3** "Сгенерировать 10 задач" lists all ten new tasks with a creation time.
- **AC4** Marking a task "Выполнено?" on the edit page lists it struck through, with `· Выполнено:` and the current time.
- **AC5** Changing the text or tag of a completed task, leaving it completed, changes neither time.
- **AC6** Unmarking a completed task removes the completion part. Marking it again shows a new completion time.
- **AC7** Shown times match the viewer's clock: in UTC+3, a task created at 13:15 local time shows `13:15`, not `10:15`. The page source has `datetime` attributes in UTC with a `Z` suffix.
- **AC8** With JavaScript off, times show in UTC with the `UTC` suffix.
- **AC9** Starting with an empty `data/` creates `todos` with both columns, and AC2–AC6 hold.
- **AC10** Pagination, "Удалить", "Удалить все задачи на странице" and "Сгенерировать 10 задач" still work.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-10-27 | First version. |
