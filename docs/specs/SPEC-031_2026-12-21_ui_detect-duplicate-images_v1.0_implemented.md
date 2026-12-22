# SPEC-031: Detect duplicate images

- **ID:** SPEC-031
- **Created:** 2026-12-21
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #73

## Requirements

Compare uploaded image bytes by SHA-256 with stored task images before replacing a file. Show matching task links and keep the original task unchanged on duplicate uploads.

## Acceptance criteria

Upload identical files under different names. Check links, unique uploads, re-upload on the same task and preservation of existing data.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
