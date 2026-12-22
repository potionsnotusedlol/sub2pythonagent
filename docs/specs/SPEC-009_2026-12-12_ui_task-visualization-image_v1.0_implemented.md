# SPEC-009: Task visualization image

- **ID:** SPEC-009
- **Created:** 2026-12-12
- **Area:** ui
- **Version:** v1.0
- **Status:** implemented

## 1. Goal

The `/visualize.png` page returns a picture of the tasks. By default it is a treemap of the tasks by tag. With `?kind=wordcloud` it is a word cloud of the words in the task details. The picture is generated from the database on each request. The list page, the edit page and the add form do not change.

## 2. Background

What the app does today:

- The `Todo` model (`app/models.py`) has `title`, `details`, `completed`, `tag`, `created_at` and `completed_at`. The tag is one of the values of the `Tags` enum: `учёба`, `личное`, `планы`.
- The footer opens the HTML page `/visualize` from #122. That page embeds `/visualize.png`.
- The app does not generate images and has no image libraries. `requirements.txt` lists the packages the app uses.
- The database is read with `AsyncSession` through `get_db` (SPEC-004).

## 3. Definitions

- **Treemap**: a picture where each tag is a rectangle, and the area of the rectangle is proportional to the number of tasks with that tag.
- **Word cloud**: a picture where each word from the task details is drawn in a size that depends on how often the word appears.
- **Word**: a run of letters or digits between spaces or punctuation, compared in lowercase.

## 4. Requirements

### R1. `/visualize.png` returns a PNG picture

`GET /visualize.png` returns status `200` with the content type `image/png` and the body of a PNG file.

### R2. The default picture is a treemap by tag

Without the parameter `kind`, or with `kind=treemap`, the picture is a treemap of the tasks by tag:

- each tag with at least one task is one rectangle;
- the area of the rectangle is proportional to the number of tasks with that tag;
- each rectangle shows the tag name and the number of tasks;
- tags with no tasks are not drawn.

### R3. `kind=wordcloud` returns a word cloud of the details

With `kind=wordcloud`, the picture is a word cloud built from the `details` of all tasks:

- words are compared in lowercase, and punctuation is removed;
- empty `details` add no words;
- the size of a word depends on how often it appears in all the details;
- the most frequent words are drawn largest.

### R4. An unknown kind is rejected

Any value of `kind` other than `treemap` or `wordcloud` returns status `400` with the text «Unknown kind», and no picture.

### R5. An empty source still gives a picture

- With no tasks, the treemap picture shows the text «Нет задач».
- With no words in the details, the word cloud picture shows the text «Нет слов». The status is `200` in both cases.

### R6. The picture is not stored

The picture is generated for each request from the current database. No file is written to disk, and no picture is kept between requests.

### R7. Other pages do not change

The list page, the edit page, the add form, the delete and toggle routes, and the generation script keep their behaviour and their status codes.

## 5. Acceptance criteria

Verify in Docker, with the run command from `CLAUDE.md` on a copy of `data/`, so the real database is not changed.

- [ ] `GET /visualize.png` on a database with tasks returns `200`, the content type `image/png`, and a body that starts with the PNG signature.
- [ ] The treemap has one rectangle for each tag with tasks, and no rectangle for a tag without tasks.
- [ ] Changing the number of tasks with one tag changes the size of that tag's rectangle in the next request.
- [ ] `GET /visualize.png?kind=wordcloud` returns `200` and a PNG.
- [ ] A word that appears in many details is drawn larger than a word that appears once. Checked on a small set of details that is set up for the test.
- [ ] `GET /visualize.png?kind=other` returns `400` with «Unknown kind».
- [ ] On an empty `data/` folder, `GET /visualize.png` returns `200` with a picture, and `GET /visualize.png?kind=wordcloud` returns `200` with`app/main.py`: a picture.
- [ ] No file is created in `data/` or `app/` by a request to `/visualize.png`.
- [ ] With #122 installed the footer opens `/visualize` and the page loads `/visualize.png`.
- [ ] The list page, the edit page, the add form and `scripts/generate.sh` (which adds the text `asdas`) work as before.
- [ ] The acceptance criteria of SPEC-001 to SPEC-008 still pass.

## 6. Design notes

These notes are not requirements. The implementation may differ if the requirements hold.

- `requirements.txt`: add `matplotlib`, `squarify` (for the treemap layout) and `wordcloud`. Pin versions that install on Python 3.12, as the other packages are pinned.
- `app/main.py`: a route `@app.get("/visualize.png")` that reads the tasks through `get_db`, builds the picture and returns it as `Response(content=..., media_type="image/png")`. The picture is drawn in memory with `io.BytesIO`.
- Use the `Agg` backend of matplotlib, because the container has no display.
- The treemap uses the counts from one `GROUP BY tag` query. The word cloud uses the `details` of all tasks, read once.
- The text «Нет задач» and «Нет слов» is drawn with matplotlib on an empty figure.

## 7. Out of scope

- A page with HTML around the picture. The route returns the picture itself.
- Filtering the picture by date, tag or page.
- Other chart types besides the treemap and the word cloud.
- Caching of the picture.
- Showing the visualization on the list page.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-12 | First version. |
