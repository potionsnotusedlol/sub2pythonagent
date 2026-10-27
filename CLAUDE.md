# Lab Task 1

The goal is to execute different tasks using Docker/FastAPI.

Codebase is in /app, DB is in /data.

If needed, python packages can ONLY be installed via `python3 -m pip install <required_package>`. To do that, `source venv/bin/activate` is required.

Every task given should be committed to a feature branch.

Using local machine to launch the application is not allowed, use Docker only.

## Git workflow

1. Never commit to `master`. Each task gets its own feature branch, named `feature/<short-kebab-name>`.
2. Derive the branch from the branch the task builds on: `master` for independent work, or the current feature branch when the task depends on it. Right after creating the branch, record its parent: `git config branch.<feature-branch>.parent <parent-branch>`.
3. Commit only the files the task changes, staged by name. Never use `git add -A`, `git add .` or `git commit -a`. Leave unrelated changes uncommitted and mention them in the final message.
4. Before committing code changes, verify them in Docker (see the Docker rule above).
5. Commit messages: an imperative subject of 72 characters or fewer, then a body that says what changed and why. End with `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>`, using the model you are running as.
6. Push with `git push -u origin <feature-branch>`. Never force-push or rewrite pushed commits.
7. Open a draft PR with `gh pr create --draft --base <parent-branch> --head <feature-branch>`. The base is the recorded parent, not always `master`. Push the parent first if it is not on origin. Never open a PR as ready for review.
8. PR title: a summary of the change. PR body: what changed, why, and anything a reviewer should know. End it with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
9. If a PR already exists for the branch, push the new commits and report its URL. Do not open a second PR.
10. If `gh` is missing or not logged in, push the branch and give the user this compare link, to open the draft by hand and choose "Create draft pull request": `https://github.com/<owner>/<repo>/compare/<parent-branch>...<feature-branch>?expand=1`.
11. Do not mark a PR ready for review, enable auto-merge, or merge unless the user asks.
12. After a PR merges, decide whether to delete its branch or keep it, and tell the user the decision and the reason in your final message. Delete the branch on origin (`git push origin --delete <branch>`) and locally when the PR is merged, no open PR uses the branch as its head or base, and the local branch has no commits missing from origin. Otherwise keep it, for example when the PR was closed without merging or another open PR is stacked on it. Delete locally with `git branch -d`, never `-D`. If git refuses, keep the branch and say so. If the branch is checked out, switch to its base branch first without discarding uncommitted changes.

Run `docker run --rm -p 8000:8000 -v "${PWD}/app":/code/app -v "${PWD}/data":/code/data/ 2024-4-06-lr1`.

## Specs

1. Specs live in `docs/specs/`. Name, version and update them by the rules in `docs/specs/README.md`.
2. A PR that changes or implements a spec also renames it with `git mv` and updates its header and changelog.
3. Name the spec's ID in commit subjects and PR titles, for example "Implement SPEC-001: task creation and completion times".