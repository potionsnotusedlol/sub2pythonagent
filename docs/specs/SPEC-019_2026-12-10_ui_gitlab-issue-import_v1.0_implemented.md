# SPEC-019: Import project issues as tasks

- **ID:** SPEC-019
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#90](https://github.com/potionsnotusedlol/sub2pythonagent/issues/90)

## 1. Goal

Create an `/import_issues` page that imports issues from a specified GitLab/GitWork project and creates tasks from them.

## 2. Requirements

1. The application provides a page at `/import_issues`.
2. The page provides an input for the project URL.
3. The page provides an input for the GitLab token.
4. The import converts project issues into tasks.
5. The issue title becomes the task title.
6. The issue description becomes the task description (`details`), truncated to the first 500 characters.
7. The issue creation date becomes the task creation date.

## 3. Acceptance criteria

- [ ] The `/import_issues` page is available.
- [ ] The page accepts a project URL and GitLab token.
- [ ] Issues from the specified project are converted into tasks.
- [ ] The source issue title is used as the task title.
- [ ] The source issue description is used as task details, keeping up to 500 characters.
- [ ] The source issue creation date is used as the task creation date.

## 4. Out of scope

- Importing issues from projects other than the project specified by the user.
- Mapping source issue fields not listed in the Issue.
- Adding synchronization after the initial import.
- Changing the task model beyond fields required by this mapping.

## 5. Details not specified by the Issue

The issue summary does not define the exact meaning of `GitWork`, the API endpoint/version, pagination behavior, duplicate handling, or error messages. These details must be confirmed from the Issue or reviewed before implementation; do not invent them.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
