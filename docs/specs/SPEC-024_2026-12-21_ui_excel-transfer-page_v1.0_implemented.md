# SPEC-024: Excel transfer page

- **ID:** SPEC-024
- **Created:** 2026-12-21
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #68

## Requirements

Collect the import and export actions on /export so users can upload a workbook and download all tasks without leaving the browser.
Keep /excel as a compatibility route for links and uploads. The fixed footer link in #112 opens /export directly. The workbook download remains at /export.xlsx.

## Acceptance criteria

Follow the list link, download a workbook, upload it and show success or validation feedback. Require a file for import.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
