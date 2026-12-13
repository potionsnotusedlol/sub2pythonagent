# SPEC-014: Add a task generator page

- **ID:** SPEC-014
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#89](https://github.com/potionsnotusedlol/sub2pythonagent/issues/89)

## 1. Goal

Add a `/generator` page where the user can choose the number of tasks to generate and start generation.

## 2. Requirements

1. The application provides a page at `/generator`.
2. The page provides a slider from 1 to 1000 tasks in steps of 1, initially set to 10. Show the selected count as the slider moves.
3. The page provides a button labeled `Сгенерировать`.
4. Activating the button starts generation for the selected number of tasks.

## 3. Acceptance criteria

- [ ] The `/generator` page is available.
- [ ] The slider displays the selected count and supports both endpoints (1 and 1000).
- [ ] The page has a `Сгенерировать` button.
- [ ] Activating the button generates the selected number of tasks.

## 4. Out of scope

- Changing the CLI generator script (Issue #83).
- Adding other generation options not mentioned in the Issue.
- Changing the content of generated tasks.

## 5. Details not specified by the Issue

The issue summary does not specify the exact generation mechanism. These details should follow the existing application behavior or be brought to review if a decision is needed.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
