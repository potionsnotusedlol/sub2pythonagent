# Specs

Every file in this folder except this README is a spec. A spec's file name shows its ID, creation date, area, topic, version and status, so the folder listing doubles as an index.

## File name

```
SPEC-<id>_<created>_<area>_<slug>_v<major>.<minor>_<status>.md
```

For example, `SPEC-001_2026-10-27_ui_task-timestamps_v1.0_draft.md`.

| Part               | Format                                                         | Changes                 |
|--------------------|----------------------------------------------------------------|-------------------------|
| `SPEC-<id>`        | `SPEC-` and three digits, starting at `SPEC-001`               | Never                   |
| `<created>`        | `YYYY-MM-DD`, the day the spec was first written               | Never                   |
| `<area>`           | One value from [Areas](#areas)                                 | Never                   |
| `<slug>`           | 2–5 kebab-case words of lowercase Latin letters and digits     | Never                   |
| `v<major>.<minor>` | The current version, see [Versions](#versions)                 | When the spec changes   |
| `<status>`         | `draft`, `implemented` or `superseded`, see [Status](#status)  | When the status changes |

Underscores separate the parts and appear nowhere else. A valid name matches:

```
^SPEC-[0-9]{3}_[0-9]{4}-[0-9]{2}-[0-9]{2}_[a-z]+_[a-z0-9]+(-[a-z0-9]+){1,4}_v[0-9]+\.[0-9]+_(draft|implemented|superseded)\.md$
```

### IDs

A new spec takes the number after the highest one in this folder. Numbers are never reused, even for superseded specs. If two open PRs pick the same number, the one that merges second takes the next free number before it merges.

### Areas

| Area     | What it covers                                                                    |
|----------|-----------------------------------------------------------------------------------|
| `ui`     | What the pages show: `app/templates/`, `app/static/`                              |
| `api`    | Routes and request handling: `app/main.py`                                        |
| `db`     | Data model, database and migrations: `app/models.py`, `app/database.py`           |
| `docker` | Images, run commands and scripts: `Dockerfile`, `Dockerfile_generate`, `scripts/` |
| `docs`   | Documentation and project rules: `docs/`, `CLAUDE.md`                             |

A spec that spans several areas takes the area of its goal, where the result shows up. For example, SPEC-001 changes the database, a route and the templates, but its goal is what the list page shows, so its area is `ui`. To add an area, add a row here in the PR of the first spec that needs it.

## Versions

The version tracks a spec's content: everything except its file name, header and changelog.

- A new spec starts at `v1.0`. While its first PR is open, edit it without changing the version.
- After that, each PR that changes the content bumps the version once:
  - **Minor** (`v1.0` → `v1.1`): wording, examples or fixes. Requirements and acceptance criteria stay the same.
  - **Major** (`v1.1` → `v2.0`): requirements or acceptance criteria change.
- A PR that only changes the name, header or changelog, such as a status change, keeps the version.
- Every bump adds a row to the spec's [changelog](#header-and-changelog).

## Status

| Status        | Meaning                                    | Set by                                                     |
|---------------|--------------------------------------------|------------------------------------------------------------|
| `draft`       | The current version isn't implemented yet. | The PR that adds the spec, or that bumps its major version |
| `implemented` | Code for the current version is merged.    | The PR that implements it                                  |
| `superseded`  | A newer spec replaces this one.            | The PR that adds the replacement                           |

A minor bump keeps the status, because the requirements don't change.

## Renaming

Only the version and status ever change. Rename the file with `git mv` in the same PR as the change, so `git log --follow` keeps the spec's whole history. Because names change, refer to a spec by its ID (`SPEC-001`), not by its file name.

## Header and changelog

A spec starts with its ID and title, then a header that repeats the parts of its name. The name and the header must always agree:

```markdown
# SPEC-001: Task creation and completion times

- **ID:** SPEC-001
- **Created:** 2026-10-27
- **Area:** ui
- **Version:** v1.0
- **Status:** draft
```

A superseded spec adds `- **Superseded by:** SPEC-<id>` to its header.

A spec ends with a changelog, one row per version:

```markdown
## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-10-27 | First version. |
```

## Commits and PRs

Name the spec's ID in the subject of every commit and the title of every PR that adds, changes or implements it, for example "Implement SPEC-001: task creation and completion times".
