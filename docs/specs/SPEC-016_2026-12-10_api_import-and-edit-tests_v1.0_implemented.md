# SPEC-016: Add tests for issue import and task editing

- **ID:** SPEC-016
- **Created:** 2026-12-10
- **Area:** api
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#85](https://github.com/potionsnotusedlol/sub2pythonagent/issues/85)

## 1. Goal

Implement tests for the `import_issues` route and for task editing.

## 2. Requirements

1. Add tests for the `import_issues` route.
2. Add tests for task editing.
3. The tests verify the behavior of the corresponding application functionality.

## 3. Acceptance criteria

- [x] The `import_issues` route has automated tests.
- [x] Task editing has automated tests.
- [x] The tests can be run using the test procedure adopted by the project.

## 4. Out of scope

- Implementing or changing the `import_issues` functionality.
- Changing task-editing behavior.
- Adding tests for unrelated routes or features.

## 5. Details not specified by the Issue

The issue summary does not specify the test framework, exact test cases, fixtures or coverage target. The test implementation must follow the project's existing test conventions if present. Since the archive does not contain an existing test directory, the test setup is an implementation detail to be reviewed, not a reason to expand the feature scope.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
