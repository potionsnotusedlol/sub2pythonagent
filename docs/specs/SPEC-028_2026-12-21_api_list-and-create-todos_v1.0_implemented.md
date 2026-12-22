# SPEC-028: List and create todos

- **ID:** SPEC-028
- **Created:** 2026-12-21
- **Area:** api
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #71

## Requirements

Exercise /list and /add against an isolated database to catch changes to ordering, page boundaries and form validation.

## Acceptance criteria

Run the suite twice. Verify successful creation, redirects, escaping and length boundaries. Invalid submissions must leave the database unchanged.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
