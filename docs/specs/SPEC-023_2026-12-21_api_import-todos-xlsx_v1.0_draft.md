# SPEC-023: Import todos xlsx

- **ID:** SPEC-023
- **Created:** 2026-12-21
- **Area:** api
- **Version:** v1.0
- **Status:** draft
- **Issue:** #69

## Requirements

Validate the seven columns from #82 before importing an XLSX workbook via POST /import.xlsx. Reject conflicting IDs and invalid rows as a single transaction to avoid partial imports.

## Acceptance criteria

Round-trip an exported workbook into an empty database. Reject malformed files, duplicate IDs and invalid completion dates without changing existing tasks.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
