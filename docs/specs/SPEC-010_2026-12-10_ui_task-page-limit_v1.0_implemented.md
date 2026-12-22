# SPEC-010: Configure the task list limit

- **ID:** SPEC-010
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#87](https://github.com/potionsnotusedlol/sub2pythonagent/issues/87)

## 1. Goal

Add a field on the main page that allows the user to configure `limit`.

## 2. Requirements

1. The main page provides a field for setting `limit`.
2. The selected value is used as the `limit` parameter for displaying the task list.
3. The existing meaning of `limit` is retained: it controls the number of tasks shown on a page.

## 3. Acceptance criteria

- [ ] A `limit` field is available on the main page.
- [ ] The user can submit a value for `limit`.
- [ ] The task list uses the submitted `limit` value.

## 4. Out of scope

- Persisting the value as a user preference.
- Adding unrelated pagination controls.
- Adding validation limits not stated in the Issue.
- Changing task sorting or filtering.

## 5. Details not specified by the Issue

The issue summary does not specify the field type, allowed range, default value, or whether the selected value must persist after other actions. Do not invent additional product requirements for these points; retain existing application behavior unless implementation requires a decision, then submit that decision for review.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
