# SPEC-034: Telegram mini app https

- **ID:** SPEC-034
- **Created:** 2026-12-21
- **Area:** docker
- **Version:** v1.0
- **Status:** implemented
- **Issue:** #78

## Requirements

Serve the Mini App from #92 through an HTTPS reverse proxy. Provide a way to configure the Telegram bot menu for the public URL without committing credentials.

## Acceptance criteria

Verify HTTPS proxying in Docker, reject insecure bot URLs and test menu configuration with a simulated bot API. Live Telegram verification requires a public domain and bot.

## Changelog

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-21 | First version. |
