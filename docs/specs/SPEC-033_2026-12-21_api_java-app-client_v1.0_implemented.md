# SPEC-033: Java app client

- **ID:** SPEC-033
- **Created:** 2026-12-21
- **Area:** api
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #77

## Requirements

Provide a configurable JSON collection client for the Java service. Read objects with GET and create objects with POST without hard-coding a participant deployment.

Support the PZ8 GeometryWire TCP server as well. Reuse the snapshot reader from #91 for paged point, circle and path previews. Add points, circles and manual paths with a bounded wait for an empty success frame. Reject invalid geometry before sending.

## Acceptance criteria

Check list and creation requests, empty creation responses, timeouts, invalid JSON and HTTP failures with a simulated service.
Verify creation and retrieval of all three geometry types against an isolated PZ8 server. Check invalid input and failed or malformed acknowledgements.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
