# SPEC-020: Display geometric objects from the participant's Java service

- **ID:** SPEC-020
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** draft
- **Issue:** [#91](https://github.com/potionsnotusedlol/sub2pythonagent/issues/91)

## Goal

Display the participant's PZ8 geometry on the FastAPI page described in
[#77](https://github.com/potionsnotusedlol/sub2pythonagent/issues/77#issuecomment-7928444794).

## Requirements

1. Link the task list to GET /java-app and provide a return link.
2. When TODO_JAVA_HOST is set, request a single read-only EXPORT of ALL
   entries in insertion order using the PZ8 GeometryWire protocol over TCP.
   TODO_JAVA_PORT defaults to 8080 as in the supplied IDE configuration.
3. Show IDs, point coordinates, circle centres and radii, and ordered paths
   with point counts, endpoints and producer IDs. Preserve the axes and
   aspect ratio of path previews. Indicate sampled previews of long paths.
4. Bound the number of cards per response. Keep addresses under server
   control. Reject invalid frames and time out without exposing internals.
   Distinguish an empty result from a failed request.
5. Without a TCP host, preserve the optional HTTP collection via #144
   and the browser UI link or embed. Show labelled examples only when no
   service is configured. Do not silently fall back on connection failure.

## Acceptance criteria

- [x] The task list links to the geometry page and back.
- [x] Live records agree with PZ8 Client for all three lists.
- [x] A zero-radius circle and a single-point path are visible.
- [x] Large collections remain navigable. Long paths retain both endpoints.
- [x] Empty, disconnected and malformed responses have distinct handling.
- [x] Existing HTTP, UI-only and example modes remain accessible.

## Out of scope

Editing the Java data, provisioning a Java server (#106) and adding
configurable server-side page size and page parameters (#110).

## Changelog

| Version | Date | Change |
|---------|------|--------|
| v1.0 | 2026-12-10 | First draft. Aligned the open PR with the supplied PZ8 protocol. |
