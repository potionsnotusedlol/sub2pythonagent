# SPEC-008: Export all tasks to an Excel file

- **ID:** SPEC-008
- **Created:** 2026-12-10
- **Area:** api
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#82](https://github.com/potionsnotusedlol/sub2pythonagent/issues/82)

## 1. Goal

Provide a way to download all tasks stored in the application as an `.xlsx` file.

## 2. Requirements

1. The application provides an action that downloads all tasks as an Excel workbook (`.xlsx`).
2. The export contains all tasks, not only the tasks currently visible on the current list page.
3. The workbook contains these columns:
   - `id`
   - `title`
   - `details`
   - `completed`
   - `tag`
   - creation date
   - completion date
4. The exported values correspond to the task data stored in the application.
5. The suggested library is pandas. The issue recommends pandas; it does not prescribe a specific implementation beyond the XLSX result.

## 3. Acceptance criteria

- [ ] The user can download an `.xlsx` file from the application.
- [ ] The file contains all tasks.
- [ ] The file contains the seven columns listed in the issue.
- [ ] The exported values correspond to the stored task fields.
- [ ] Tasks without a completion date have an empty completion-date value.

## 4. Out of scope

- Importing tasks from Excel.
- Changing task data during export.
- Adding filters to the export.
- Defining additional columns not listed in the issue.

## 5. Details not specified by the Issue

The issue summary does not specify the exact URL or placement of the download action, the displayed column captions for the two date fields, or formatting requirements for dates. These are implementation details and must not expand the feature scope.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
