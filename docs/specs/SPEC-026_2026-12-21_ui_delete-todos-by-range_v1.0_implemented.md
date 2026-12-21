# SPEC-026: Delete todos by range

- **ID:** SPEC-026
- **Created:** 2026-12-21
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #75

## Requirements

Offer separate POST actions for deleting all tasks or an inclusive range of positive task IDs. Require explicit confirmation to prevent accidental bulk deletion.

## Acceptance criteria

Reject missing confirmation, missing bounds and reversed ranges. Preserve tasks outside the range and verify confirmed deletion across pages.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
