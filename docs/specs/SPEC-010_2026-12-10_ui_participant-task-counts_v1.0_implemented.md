# SPEC-010: Completed task counts by participant

- **ID:** SPEC-010
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented

## Goal

Show each participant's full name and number of completed tasks on the home page. A completed task counts toward its author.

## Requirements

- Set `TODO_PARTICIPANTS` at application startup to a JSON object mapping stable participant IDs to full names. For example, `{"p1":"Анна Иванова","p2":"Олег Соколов"}`. Keep the same IDs when correcting names. An unset setting means the roster is empty.
- When a roster is configured, offer an optional author selection on the existing add form. Store the selected ID with the task. Reject an unknown ID without creating a task. Requests that omit it continue to work.
- Add a nullable author ID to existing and new databases. Earlier tasks and tasks created without an author, including generated tasks, have no participant attribution. Editing or toggling a task preserves its author.
- List configured participants in roster order, including participants with zero completed tasks. Count completed tasks across the entire database regardless of the current list page. Tasks without a configured author contribute to no participant total.
- Registration and the use of the signed-in user for attribution are covered by issue #109.

To try this setup in Docker, include `-e 'TODO_PARTICIPANTS={"p1":"Анна Иванова","p2":"Олег Соколов"}'` among the options of the application's `docker run` command.

## Acceptance criteria

- [ ] With two configured participants and a fresh database, both names appear with a count of zero.
- [ ] Create tasks for both participants and complete tasks at different list offsets. The summary counts all completed tasks by author even when the visible list is paginated.
- [ ] Reopening or deleting a completed task reduces only its author's count.
- [ ] After upgrading a database with existing tasks, those tasks remain available and unattributed. Adding without an author remains supported. Submitting an unknown author ID returns an error and creates no task.
- [ ] With an empty roster, the home page works without the participant block or author selector.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-10 | First version. |
