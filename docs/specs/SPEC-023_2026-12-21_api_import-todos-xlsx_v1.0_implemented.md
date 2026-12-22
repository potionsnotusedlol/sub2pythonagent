# SPEC-023: Import todos xlsx

- **ID:** SPEC-023
- **Created:** 2026-12-21
- **Area:** api
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #69

## Requirements

Validate the seven columns from #82 before importing an XLSX workbook via POST /import.xlsx. Reject conflicting IDs and invalid rows as a single transaction to avoid partial imports.

POST /import.xlsx accepts a multipart file (8 MiB, 32 MiB expanded, 10,000 rows). Use one worksheet with the exact export header. Require positive unique 32-bit IDs, nonblank titles up to 500 characters, optional text details, a Boolean, a known tag and a creation timestamp. Only completed tasks require a completion timestamp at or after creation. Reject formulas. Return the imported count or HTTP 409 for existing IDs, 413 for limits and 422 for invalid data.

## Acceptance criteria

Round-trip an exported workbook into an empty database. Reject malformed files, duplicate IDs and invalid completion dates without changing existing tasks.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
