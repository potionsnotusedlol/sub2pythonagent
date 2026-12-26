# SPEC-026: Delete todos by range

- **ID:** SPEC-026
- **Created:** 2026-12-21
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #75

## Requirements

- Offer inclusive ranges by positive ID, UTC creation date or one-based position across pages. Positions follow the list order (highest ID first). Display the position next to each ID.
- Apply active list filters (repeated tag, from and to as in #74 and #93) to ranges. Keep full deletion a separate choice that explicitly ignores filters. Missing creation times never match a date range.
- Preview the count and up to five examples before confirming a POST. Reject stale or altered selections. Never delete on preview or offer confirmation for an empty selection.

## Acceptance criteria

- Verify both endpoints of each interval, including gaps in IDs, the last day up to midnight, filtered positions across page boundaries and an upper position beyond the last task.
- Reject missing, invalid or reversed bounds, missing confirmation and a changed selection. Cancellation must leave the database intact.
- Confirm that filtered ranges preserve other tasks and that explicit full deletion removes all tasks across pages.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
