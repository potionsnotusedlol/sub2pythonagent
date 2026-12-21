# SPEC-020: Display geometric objects from the participant's Java service

- **ID:** SPEC-020
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** draft
- **Issue:** [#91](https://github.com/potionsnotusedlol/sub2pythonagent/issues/91)

## Goal

Display the participant's geometric objects on a FastAPI page. See the
[clarification in #77](https://github.com/potionsnotusedlol/sub2pythonagent/issues/77#issuecomment-7928444794).

## Requirements

1. Link the task list to GET /java-app and provide a return link.
2. Use JavaClient from #144 (SPEC-033) for a read-only request to the
   server-configured TODO_JAVA_COLLECTION_URL. Accept an array or a Spring
   page with a content array. Never take the upstream URL from a form.
3. Display each object's name or type, available ID and parameters.
   Draw a schematic preview for supported shapes with valid dimensions.
   Use escaped text for other objects, including unsupported shapes.
4. Distinguish an empty collection from a failed request. Never substitute
   sample data for a configured service. Without either URL, explicitly
   label local examples. Preserve the existing optional TODO_JAVA_APP_URL
   link and UI-only embedding when a browser URL is supplied.
5. The proposed field names in README.md are provisional. Confirm them
   against the participant's service before marking this spec implemented.

## Acceptance criteria

- [ ] The list links to the page and the return link resolves to home.
- [ ] The same objects in a list and a content array render equivalently.
- [ ] Unknown types and invalid dimensions retain their data without misleading drawings.
- [ ] Examples, empty results and failures are clearly distinguishable.
- [ ] The configured Java service returns objects that match the rendered data.

## Out of scope

Changing the Java application, creating records, deploying the service (#106)
and adding API pagination controls (#110).

## Changelog

| Version | Date | Change |
|---------|------|--------|
| v1.0 | 2026-12-10 | First draft. Clarified the geometry view while #131 is open. |
