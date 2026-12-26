# SPEC-012: Move the task list to /list and add /visualize

- **ID:** SPEC-012
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#81](https://github.com/potionsnotusedlol/sub2pythonagent/issues/81)

## 1. Goal

Move the task list to the `/list` route and create a `/visualize` page containing a visualization image.

## 2. Requirements

1. The task list is available at `/list`.
2. A page is available at `/visualize`.
3. The `/visualize` page displays an image used for visualization.
4. The visualization itself is created by another participant. This Issue covers the page and display of the supplied visualization, not creation of the visualization.

## 3. Acceptance criteria

- [x] The task list can be opened at `/list`.
- [x] The `/visualize` page can be opened.
- [x] The `/visualize` page displays the visualization image supplied by the responsible participant.

## 4. Out of scope

- Creating or calculating the visualization itself.
- Changing the data represented by the visualization unless required by the supplied asset/interface.
- Adding other pages or visualizations.

## 5. Details not specified by the Issue

The issue summary does not specify the image format, its delivery location, or whether the root route `/` should redirect to `/list`. These details must be confirmed from the supplied asset or existing project conventions; they are not additional feature requirements.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
