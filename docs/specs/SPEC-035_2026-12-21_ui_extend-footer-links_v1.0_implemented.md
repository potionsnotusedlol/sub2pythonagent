# SPEC-035: Extend footer links

- **ID:** SPEC-035
- **Created:** 2026-12-21
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #76

## Requirements

Extend the shared footer with links to available navigation pages including /import_log and /import_issues as their routes land. Skip actions requiring POST or task IDs.

## Acceptance criteria

Check the list and edit pages, registered optional routes and missing routes. Ensure added links resolve and appear only once. Preserve the three fixed links from SPEC-008. Use /export for the Excel page without listing its /excel alias. Keep /export.xlsx as a distinct download.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
