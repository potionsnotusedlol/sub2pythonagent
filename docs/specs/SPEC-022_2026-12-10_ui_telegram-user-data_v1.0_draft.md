# SPEC-022: Display the current user's data in the Telegram Mini App

- **ID:** SPEC-022
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** draft
- **Issue:** [#95](https://github.com/potionsnotusedlol/sub2pythonagent/issues/95)

## 1. Goal

Display the current user's data in the Telegram Mini App.

## 2. Requirements

1. The Telegram Mini App displays data for the current user.
2. The displayed data belongs to the user currently opening the Mini App.

## 3. Acceptance criteria

- [ ] Opening the Telegram Mini App displays the current user's data.
- [x] The displayed data corresponds to the current Mini App user.

## 4. Out of scope

- Adding user data fields or profile features not required by the Issue.
- Adding account registration or authentication outside the Telegram Mini App requirement.
- Changing task ownership or introducing per-user task separation unless explicitly required by the Issue.

## 5. Details not specified by the Issue

The issue summary does not list which user fields must be displayed. It also does not specify the validation or trust model for Telegram user data. These points must be clarified from the full Issue or reviewed before implementation; this specification does not assume a field list.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
