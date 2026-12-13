# SPEC-021: Run the frontend as a Telegram Mini App

- **ID:** SPEC-021
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** draft
- **Issue:** [#92](https://github.com/potionsnotusedlol/sub2pythonagent/issues/92)

## 1. Goal

Run the current frontend as a Telegram Mini App. If this cannot be achieved, use a template for a Telegram Mini App frontend and expose the list of all tasks there.

## 2. Requirements

1. Attempt to run the current frontend as a Telegram Mini App.
2. If the current frontend cannot be run as a Telegram Mini App, use a template of a Telegram Mini App frontend.
3. In the template-based alternative, provide the list of all tasks.

## 3. Acceptance criteria

- [ ] The current frontend runs as a Telegram Mini App; or, if that is not possible,
- [ ] A Telegram Mini App frontend based on a template is provided.
- [ ] In the template-based alternative, the Mini App displays the list of all tasks.

## 4. Out of scope

- Displaying current Telegram user data (Issue #95).
- Adding unrelated Telegram bot functionality.
- Changing task features not needed to expose the task list in the Mini App.

## 5. Details not specified by the Issue

The issue summary does not specify the Telegram bot, public URL, deployment/HTTPS arrangement, or the template to use if the fallback is required. These are prerequisites or implementation decisions and must be confirmed before implementation.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
