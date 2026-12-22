# SPEC-030: Import issues pagination

- **ID:** SPEC-030
- **Created:** 2026-12-21
- **Area:** api
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #80

## Requirements

Handle paginated issue imports from #90 when servers provide next-page headers or omit them. Keep imports atomic across page failures.

## Acceptance criteria

Check 101 issues, exact page boundaries, empty responses, invalid pagination and a failed second page without writing a partial batch.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
