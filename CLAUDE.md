# Lab Task 1

The goal is to execute different tasks using Docker/FastAPI.

Codebase is in /app, DB is in /data.

If needed, python packages can ONLY be installed via `python3 -m pip install <required_package>`. To do that, `source venv/bin/activate` is required.

Every task given is worked on in its own branch, created from an issue (see Git workflow).

Using local machine to launch the application is not allowed, use Docker only.

## Git workflow

1. Never commit to `master`. Before creating a branch, open an issue that describes the task (`gh issue create --assignee @me`, so the issue is assigned to you). Issues are only for tasks that change the project. Do not open an issue for a review request or any other review step: request review on the PR and handle requested changes there. Each task gets its own branch, named `<prefix><issue-number>-<short-kebab-name>`, for example `feature/12-task-length-limit`. The prefix matches the commit type:
   - `feat` → `feature/`
   - `fix` → `fix/`
   - `chore` → `chore/`
   - `docs` → `docs/`
   - `refactor` → `refactor/`
   - `test` → `test/`
2. Derive the branch from the branch the task builds on: `master` for independent work, or the current feature branch when the task depends on it. Right after creating the branch, record its parent: `git config branch.<feature-branch>.parent <parent-branch>`.
3. Commit only the files the task changes, staged by name. Never use `git add -A`, `git add .` or `git commit -a`. Leave unrelated changes uncommitted and mention them in the final message.
4. Before committing code changes, verify them in Docker (see the Docker rule above).
5. Commit messages use the conventional format `<type>(<scope>): <imperative description>`, with the type one of `feat`, `fix`, `chore`, `docs`, `refactor`, `test`. The scope is optional, for example `api`, `ui`, `db` or `docker`. The subject is 72 characters or fewer. Then a body that says what changed and why. End with `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>`, using the model you are running as.
6. Push with `git push -u origin <feature-branch>`. Never force-push or rewrite pushed commits.
7. Open the PR as a draft when the work starts: `gh pr create --draft --base <parent-branch> --head <feature-branch>`. The base is the recorded parent, not always `master`. Push the parent first if it is not on origin. When the work is done, run `gh pr ready <number>` so the PR is ready for review, and the user can review and merge it without extra steps. Right after that, request a review from the reviewer `MistrFey` with `gh pr edit <number> --add-reviewer MistrFey`. If the reviewer has requested changes, push the fixes and request a review again from the same person who requested them, not from a new reviewer.
8. PR title: conventional format `<type>(<scope>): <summary>`, the same type as the branch. PR body starts with `Closes #<issue>` on its own line, so GitHub closes the issue when the PR is merged. Then what changed, why, and anything a reviewer should know. End it with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
9. If a PR already exists for the branch, push the new commits and report its URL. Do not open a second PR.
10. If `gh` is missing or not logged in, push the branch and give the user this compare link, to open the draft by hand and choose "Create draft pull request": `https://github.com/<owner>/<repo>/compare/<parent-branch>...<feature-branch>?expand=1`.
11. Do not enable auto-merge or merge a PR unless the user asks. The user merges PRs.
12. After a PR merges, decide whether to delete its branch or keep it, and tell the user the decision and the reason in your final message. Delete the branch on origin (`git push origin --delete <branch>`) and locally when the PR is merged, no open PR uses the branch as its head or base, and the local branch has no commits missing from origin. Otherwise keep it, for example when the PR was closed without merging or another open PR is stacked on it. Delete locally with `git branch -d`, never `-D`. If git refuses, keep the branch and say so. If the branch is checked out, switch to its base branch first without discarding uncommitted changes.

Run `docker run --rm -p 8000:8000 -v "${PWD}/app":/code/app -v "${PWD}/data":/code/data/ 2024-4-06-lr1`.

## Specs

1. Specs live in `docs/specs/`, one file per spec. Every file there except `README.md` is a spec.
2. Name each spec `SPEC-<id>_<created>_<area>_<slug>_v<major>.<minor>_<status>.md`, for example `SPEC-001_2026-10-27_ui_task-timestamps_v1.0_draft.md`. Underscores separate the parts and appear nowhere else. A valid name matches:

   ```
   ^SPEC-[0-9]{3}_[0-9]{4}-[0-9]{2}-[0-9]{2}_[a-z]+_[a-z0-9]+(-[a-z0-9]+){1,4}_v[0-9]+\.[0-9]+_(draft|implemented|superseded)\.md$
   ```

3. The ID, creation date, area and slug never change:
   - `SPEC-<id>`: `SPEC-` and three digits. A new spec takes the number after the highest one in `docs/specs/`, starting at `SPEC-001`. Never reuse a number, even for a superseded spec. If two open PRs pick the same number, the one that merges second takes the next free number before it merges.
   - `<created>`: `YYYY-MM-DD`, the day the spec was first written.
   - `<area>`: one of:
     - `ui`: what the pages show (`app/templates/`, `app/static/`)
     - `api`: routes and request handling (`app/main.py`)
     - `db`: data model, database and migrations (`app/models.py`, `app/database.py`)
     - `docker`: images, run commands and scripts (`Dockerfile`, `Dockerfile_generate`, `scripts/`)
     - `docs`: documentation and project rules (`docs/`, `CLAUDE.md`)

     A spec that spans several areas takes the area of its goal, where the result shows up. For example, SPEC-001 changes the database, a route and the templates, but its goal is what the list page shows, so its area is `ui`. To add an area, add it to this list in the PR of the first spec that needs it.
   - `<slug>`: 2–5 kebab-case words of lowercase Latin letters and digits, naming the topic.
4. The version tracks a spec's content: everything except its file name, header and changelog.
   - A new spec starts at `v1.0`. While its first PR is open, edit it without changing the version.
   - After that, each PR that changes the content bumps the version once. Minor (`v1.0` → `v1.1`) for wording, examples or fixes that keep the requirements and acceptance criteria. Major (`v1.1` → `v2.0`) when requirements or acceptance criteria change.
   - A PR that only changes the name, header or changelog, such as a status change, keeps the version.
   - Every bump adds a row to the spec's changelog.
5. The status is one of:
   - `draft`: the current version isn't implemented yet. Set by the PR that adds the spec or bumps its major version.
   - `implemented`: code for the current version is merged. Set by the PR that implements it.
   - `superseded`: a newer spec replaces this one. Set by the PR that adds the replacement, which also adds `- **Superseded by:** SPEC-<id>` to the old spec's header.

   A minor bump keeps the status, because the requirements don't change.
6. Only the version and status ever change. Rename the file with `git mv` in the same PR as the change, so `git log --follow` keeps the spec's whole history. Refer to a spec by its ID (`SPEC-001`), not by its file name.
7. A spec starts with its ID and title, then a header that repeats the parts of its name, and ends with a changelog with one row per version. The name and the header must always agree:

   ```markdown
   # SPEC-001: Task creation and completion times

   - **ID:** SPEC-001
   - **Created:** 2026-10-27
   - **Area:** ui
   - **Version:** v1.0
   - **Status:** draft

   ...

   ## Changelog

   | Version | Date       | Change         |
   |---------|------------|----------------|
   | v1.0    | 2026-10-27 | First version. |
   ```

8. Name the spec's ID in the subject of every commit and the title of every PR that adds, changes or implements it, for example "Implement SPEC-001: task creation and completion times".
9. Every change to the codebase is made by a spec. The codebase is `app/`, `Dockerfile`, `Dockerfile_generate`, `scripts/` and `requirements.txt`. Nothing in it changes unless a spec in `docs/specs/` describes the change:
   - The spec and the code of one task live in the same feature branch, the one from rule 1. There is no separate spec branch and no separate spec PR.
   - The first commit of the branch adds the spec with status `draft`. Code commits come after it. The commit subjects, the PR title and the PR body name the spec ID.
   - When the code is done, the spec's status and version are set as rules 4 and 5 say, in the same branch.
   - If a change has no spec, write the spec first. Do not change the code without one.
   - Changes to `docs/` and `CLAUDE.md` do not need a spec.
10. The acceptance criteria of a spec are written by the person who asked for the change, not by the developer or the AI implementer. The implementer does not write, edit or delete them. If a spec has no acceptance criteria from the requester, it stays `draft` and the implementation waits.