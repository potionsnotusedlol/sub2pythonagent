# SPEC-013: Filter tasks by creation date

- **ID:** SPEC-013
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#93](https://github.com/potionsnotusedlol/sub2pythonagent/issues/93)

## 1. Goal

Add filtering of tasks by their creation date, with start and end date values selected through a calendar widget.

## 2. Requirements

1. The task list can be filtered by task creation date.
2. The filter provides a start date (`от`) and an end date (`до`).
3. Dates are selected using a ready-made calendar widget.
4. The user may specify both dates.
5. The user may specify only one date. When only one date is specified, it is treated as the start date: show tasks created on that date and later.
6. The filtering field is the task creation date.

## 3. Acceptance criteria

- [ ] The task list can be filtered using a start date.
- [ ] The task list can be filtered using an end date.
- [ ] The task list can be filtered using both dates.
- [ ] When only the start date is specified, tasks from that date onward are shown.
- [ ] The date values can be selected using a calendar widget.

## 4. Out of scope

- Filtering by completion date.
- Filtering by task title, details or tag.
- Adding other filter types.

## 5. Details not specified by the Issue

The issue summary does not define the behavior when the end date is provided without a start date, nor does it prescribe a specific calendar-widget library. These points must not be silently turned into additional requirements.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
