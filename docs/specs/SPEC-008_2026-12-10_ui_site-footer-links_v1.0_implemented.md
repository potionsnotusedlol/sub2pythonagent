# SPEC-008: Site footer with links

- **ID:** SPEC-008
- **Created:** 2026-12-10
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

Every page of the site ends with a footer that links to the main pages: the list, the export and the visualization. A user reaches each of them from any page in one click. The footer does not change the content of the pages.

## 2. Background

What the app does today:

- Every page extends `app/templates/base.html`, which holds the page frame, the `<main>` block with the heading «ToDo - список задач», and the script that converts `<time>` values to local time (SPEC-001). `index.html` and `edit.html` fill the `content` block.
- The list is the main page `/` (`app/main.py`). There is no other page with a link to the list.
- No export page and no visualization page exist yet. They come from other tasks (GitHub issues #68 and #98 in the task lists). This spec only adds the links.

## 3. Definitions

- **Footer**: the block at the bottom of the page, after the `<main>` block, with the links from R1.
- **Target page**: the page a footer link opens.

## 4. Requirements

### R1. The footer has three links

The footer shows three links, in this order:

| Text         | Target      |
|--------------|-------------|
| Список       | `/`         |
| Экспорт      | `/export`   |
| Визуализация | `/visualize` |

The links use the paths above. The paths do not depend on the request.

### R2. The footer is on every page

The footer is added to `base.html`, so every page that extends it shows the footer below its content: the list page, the edit page and any page added later that extends `base.html`.

### R3. The footer does not change the pages

The footer adds no form, no button and no data. The list, the edit page, the add form and the delete and toggle actions keep their behaviour and their status codes. The `<time>` conversion script keeps working.

### R4. The footer has a clear visual separation

The footer sits below the content with a line above it, and its text is smaller than the page text. Styles are added to `app/static/css/main.css`, next to the existing styles.

## 5. Acceptance criteria

Verify in Docker, with the run command from `CLAUDE.md` on a copy of `data/`, so the real database is not changed.

- [ ] The list page `/` shows the footer with the links «Список», «Экспорт» and «Визуализация», in that order.
- [ ] The edit page `/edit/{id}` shows the same footer.
- [ ] Clicking «Список» opens `/`.
- [ ] The `href` of «Экспорт» is `/export` and the `href` of «Визуализация» is `/visualize`.
- [ ] Adding, editing, toggling and deleting a task work as before, and the status codes are unchanged.
- [ ] The times on the list page are still shown in local time.
- [ ] `scripts/generate.sh` still adds a todo with the text `asdas`.
- [ ] The acceptance criteria of SPEC-001 to SPEC-007 still pass.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `app/templates/base.html`: a `<footer>` element after `</main>`, with three `<a>` elements.
- `app/static/css/main.css`: a rule for `footer` with a top border, padding and a smaller font size.
- The links to `/export` and `/visualize` lead to pages that do not exist yet, so they return 404 until those pages are merged. Merge this spec after the export and visualization pages, or leave the links out until then.

## 7. Out of scope

- The export page `/export` itself (GitHub issue #68).
- The visualization page `/visualize` itself (GitHub issue #98).
- Highlighting the current page in the footer.
- Any footer content besides the three links, such as a copyright line.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
