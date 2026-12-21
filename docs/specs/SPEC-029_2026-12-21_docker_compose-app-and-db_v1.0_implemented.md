# SPEC-029: Compose app and db

- **ID:** SPEC-029
- **Created:** 2026-12-21
- **Area:** docker
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #72

## Requirements

Extend the app and PostgreSQL stack from #86 with a readiness check that queries the database. Allow local port selection and document startup and persistence.

## Acceptance criteria

Start both services, wait for readiness, create a task and verify persistence after recreating containers. Reject missing database passwords.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
