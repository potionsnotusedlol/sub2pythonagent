# SPEC-007: Task status toggle button

- **ID:** SPEC-007
- **Created:** 2026-12-08
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

On the list page each task has a button that changes its status in one click: «Выполнено» for an open task, «Не выполнено» for a completed one. The button changes the task and returns to the list page. The edit page and the add form do not change.

## 2. Background

What the app does today:

- The `Todo` model (`app/models.py`) has `title`, `completed`, `tag`, `created_at`, `completed_at` and, after SPEC-006, `details`. `completed` is a boolean and `completed_at` holds the time of completion, or is empty while the task is open.
- The list page (`app/templates/index.html`) shows completed tasks with a strike-through title and the text «Выполнено: <время>» under them. Each task has links and buttons under the title: «Редактировать» and «Удалить».
- The status is changed only on the edit page, through `POST /edit/{todo_id}`, which sets `completed` and `completed_at` together (`app/main.py`).
- `GET /delete/{todo_id}` returns 404 with «Task not found» for a missing task (SPEC-002). A POST route that changes a task follows the same rule.
- Forms that change data use `POST` and answer with a redirect (`303`), so a page refresh does not send the change again.

## 3. Definitions

- **Toggle**: a change of `completed` to its opposite value. An open task becomes completed, and a completed task becomes open.
- **Button label**: the text of the toggle button. It names the action the button performs.

## 4. Requirements

### R1. Each task on the list page has a toggle button

Every task on the list page shows one button, placed with the other task controls under the title, next to «Редактировать» and «Удалить»:

- an open task (`completed` is false) shows the button «Выполнено»;
- a completed task (`completed` is true) shows the button «Не выполнено».

The button is a form that sends `POST` to `/toggle/{id}`. Without JavaScript it works the same way.

### R2. The toggle route changes the status

`POST /toggle/{todo_id}` changes the task's `completed` to the opposite value:

- when the task becomes completed, `completed_at` is set to the current time (UTC, as for the edit page);
- when the task becomes open, `completed_at` is cleared to empty;
- the other fields (`title`, `details`, `tag`, `created_at`) do not change.

### R3. A missing task returns 404

If no task has the id in the path, `POST /toggle/{todo_id}` returns status `404` with the text «Task not found», and nothing is changed. This matches SPEC-002.

### R4. The toggle redirects to the list page

On success `POST /toggle/{todo_id}` answers with status `303` and redirects to the list page `/`. The list page then shows the new status.

### R5. Other pages keep their behaviour

- The edit page, `POST /edit/{id}`, the add form and the delete routes keep their behaviour and their status codes.
- The list page keeps the times, the strike-through title and the pagination from SPEC-001 and earlier specs. The button does not change the layout of a task beyond its own place.

## 5. Acceptance criteria

Verify in Docker, with the run command from `CLAUDE.md` on a copy of `data/`, so the real database is not changed.

- [ ] An open task shows a «Выполнено» button on the list page, and a completed task shows «Не выполнено».
- [ ] Pressing «Выполнено» on an open task makes it completed, sets `completed_at` to the current time, and shows it struck through on the list page.
- [ ] Pressing «Не выполнено» on a completed task makes it open, clears `completed_at`, and removes the strike-through.
- [ ] After a toggle the answer is a 303 redirect to `/`, and the list page does not ask to resubmit the form on refresh.
- [ ] Toggling twice returns the task to its starting status, with `completed_at` empty when it is open.
- [ ] `title`, `details` and `tag` do not change when a task is toggled.
- [ ] `POST /toggle/{id}` for a missing id returns 404 with «Task not found», and no row changes.
- [ ] The edit page still shows and saves the status as before.
- [ ] `scripts/generate.sh` still adds a todo with the text `asdas`.
- [ ] The acceptance criteria of SPEC-001 to SPEC-006 still pass.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `app/main.py`: a route `@app.post("/toggle/{todo_id}")` that loads the task the same way as `todo_delete` (SPEC-002), flips `completed`, sets or clears `completed_at` as in `todo_edit`, and returns `RedirectResponse(url="/", status_code=303)`. Reusing the `completed_at` logic of `todo_edit` keeps both routes consistent.
- `app/templates/index.html`: a form with `action="/toggle/{{ todo.id }}"` and `method="post"` next to the existing task controls, with the button text chosen from `todo.completed`.
- The button is a separate form, not part of the `delete-page` form, so it does not add the task to the bulk delete.

## 7. Out of scope

- Toggling many tasks at once.
- A toggle with JavaScript that updates the page without a reload.
- Keeping the current page of the pagination after a toggle. The redirect goes to `/`.
- A keyboard shortcut or a checkbox in place of the button.
- Changing the status from the edit page. It keeps its own checkbox.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-08 | First version. |
