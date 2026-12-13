# SPEC-017: Replace SQLite with PostgreSQL

- **ID:** SPEC-017
- **Created:** 2026-12-10
- **Area:** db
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#86](https://github.com/potionsnotusedlol/sub2pythonagent/issues/86)

## 1. Goal

Replace SQLite with PostgreSQL as the application's database.

## 2. Requirements

1. The application uses PostgreSQL instead of SQLite.
2. The application can connect to PostgreSQL and use it for its task data.
3. Existing task operations continue to use the configured application database.

## 3. Acceptance criteria

- [ ] The application connects to PostgreSQL.
- [ ] Task data is stored in PostgreSQL rather than SQLite.
- [ ] The existing task functionality works with PostgreSQL.

## 4. Out of scope

- Adding unrelated database features.
- Changing the task model fields unless required for PostgreSQL compatibility.
- Changing application functionality unrelated to the database replacement.

## 5. Details not specified by the Issue

The issue summary does not specify whether existing SQLite data must be migrated, how PostgreSQL credentials are supplied, or how the database service is run. These decisions must be confirmed before implementation; this specification does not assume a migration or a particular deployment arrangement.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
