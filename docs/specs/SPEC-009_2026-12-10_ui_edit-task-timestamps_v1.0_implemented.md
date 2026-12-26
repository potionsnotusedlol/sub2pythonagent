# SPEC-009: Show task dates on the edit page

- **ID:** SPEC-009
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#84](https://github.com/potionsnotusedlol/sub2pythonagent/issues/84)

## 1. Goal

Show the task creation date and, when present, the task completion date on the task edit page.

## 2. Requirements

1. The edit page displays the task creation date.
2. The edit page displays the task completion date if a completion date exists.
3. If the task has no completion date, the completion date is not displayed.
4. The dates are displayed as information about the task; the issue does not request editing these dates.

## 3. Acceptance criteria

- [ ] The edit page shows the creation date.
- [ ] The edit page shows the completion date when it exists.
- [ ] The edit page does not show a completion date when no value exists.
- [ ] Existing task editing remains available.

## 4. Out of scope

- Changing how creation or completion dates are recorded.
- Adding date fields to the database.
- Adding date filtering or sorting.
- Making dates editable.

## 5. Details not specified by the Issue

The issue summary does not prescribe a date format or timezone display. Reuse the project's existing date presentation where applicable; do not introduce a new date-formatting feature.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
