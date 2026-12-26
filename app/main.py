"""Main of todo app
"""
from hashlib import file_digest
import asyncio
import json
import math
import os
import random
from collections import Counter
from contextlib import asynccontextmanager
from shutil import copyfileobj
from pathlib import Path
from uuid import uuid4

from PIL import Image
from starlette.concurrency import run_in_threadpool

from loguru import logger

from fastapi import FastAPI, Request, Depends, Form, UploadFile, status, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from database import init_db, get_db
import models
from visualize import NO_TAG_LABEL, treemap_png, word_cloud_png

RANDOM_TASKS = [
    "Прочитать главу книги",
    "Сделать зарядку",
    "Купить продукты на неделю",
    "Позвонить маме",
    "Написать отчёт",
    "Убрать в комнате",
    "Выучить 20 новых слов",
    "Оплатить счета",
    "Приготовить ужин",
    "Полить цветы",
    "Сходить в спортзал",
    "Ответить на письма",
    "Записаться к врачу",
    "Разобрать почту",
    "Подготовиться к экзамену",
    "Сделать домашнее задание",
    "Вынести мусор",
    "Помыть посуду",
    "Заправить машину",
    "Прогуляться в парке",
    "Составить план на неделю",
    "Сделать резервную копию файлов",
    "Постирать одежду",
]

TASK_MAX_LENGTH = 500
TASK_TOO_LONG_ERROR = f"Задача не может быть длиннее {TASK_MAX_LENGTH} символов"

PARTICIPANTS = json.loads(os.environ.get("TODO_PARTICIPANTS", "{}"))
if not isinstance(PARTICIPANTS, dict) or any(
        not participant_id.strip() or not isinstance(full_name, str) or not full_name.strip()
        for participant_id, full_name in PARTICIPANTS.items()):
    raise ValueError("TODO_PARTICIPANTS must map non-empty participant IDs to non-empty full names")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create the schema and add missing columns before the app serves requests
    """
    await init_db()
    yield

# pylint: disable=invalid-name
templates = Jinja2Templates(directory="templates")

app = FastAPI(lifespan=lifespan)

logger = logger.opt(colors=True)
# pylint: enable=invalid-name

app.mount("/static", StaticFiles(directory="static"), name="static")

async def render_index(request: Request, database: AsyncSession, limit: int, skip: int,
        error: str = None, status_code: int = status.HTTP_200_OK):
    """Render the main page with todo list, optionally with an error message
    """
    count, completed_unassigned = (await database.execute(
        select(func.count(), func.count().filter(
            models.Todo.author_id.is_(None), models.Todo.completed.is_(True)
        ))
        .select_from(models.Todo)
    )).one()
    pages = math.ceil(count / limit)

    if skip > pages:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No such page")

    todos = (await database.scalars(
        select(models.Todo).order_by(models.Todo.id.desc()).offset(skip*limit).limit(limit)
    )).all()

    participant_summary = []
    if PARTICIPANTS:
        completed_by_author = await database.execute(
            select(models.Todo.author_id, func.count())
            .where(models.Todo.completed.is_(True), models.Todo.author_id.in_(PARTICIPANTS))
            .group_by(models.Todo.author_id)
        )
        completed_counts = {author_id: total for author_id, total in completed_by_author}
        participant_summary = [
            (full_name, completed_counts.get(participant_id, 0))
            for participant_id, full_name in PARTICIPANTS.items()
        ]

    return templates.TemplateResponse(request, "index.html",
        {"todos": todos, "page": skip, "pages": pages, "limit": limit,
         "error": error, "completed_unassigned": completed_unassigned,
         "participants": PARTICIPANTS, "participant_summary": participant_summary},
        status_code=status_code)

@app.get("/")
async def home(request: Request, database: AsyncSession = Depends(get_db),
    limit: int = 5, skip: int = 0):
    """Main page with todo list
    """
    logger.info("In home")
    return await render_index(request, database, limit, skip)

@app.post("/add")
async def todo_add(request: Request, task: str = Form(...),
        author_id: str = Form(""),
        database: AsyncSession = Depends(get_db)):
    """Add new todo
    """
    if not task.strip():
        return await render_index(request, database, limit=5, skip=0,
            error="Задача не может быть пустой",
            status_code=status.HTTP_400_BAD_REQUEST)
    if len(task) > TASK_MAX_LENGTH:
        return await render_index(request, database, limit=5, skip=0,
            error=TASK_TOO_LONG_ERROR,
            status_code=status.HTTP_400_BAD_REQUEST)
    if author_id and author_id not in PARTICIPANTS:
        return await render_index(request, database, limit=5, skip=0,
            error="Участник не найден",
            status_code=status.HTTP_400_BAD_REQUEST)
    todo = models.Todo(title=task, author_id=author_id or None)
    logger.info(f"Creating todo: {todo}")
    database.add(todo)
    await database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/generate")
async def todo_generate(request: Request, database: AsyncSession = Depends(get_db)):
    """Add 10 todos with random tasks
    """
    tasks = random.sample(RANDOM_TASKS, 10)
    logger.info(f"Generating random todos: {tasks}")
    database.add_all([models.Todo(title=task) for task in tasks])
    await database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

IMAGE_DIR = Path("../data/images")


def remove_image(name):
    """Report cleanup failures without turning a committed edit into an HTTP 500."""
    if not name:
        return
    path = IMAGE_DIR / Path(name).name
    try:
        path.unlink(missing_ok=True)
    except OSError:
        logger.exception("Could not remove task image {}", path)


def save_image(source):
    try:
        with Image.open(source, formats=["PNG", "JPEG"]) as image:
            if image.width * image.height > 20_000_000:
                raise HTTPException(400, "Слишком большое разрешение изображения")
            suffix = ".png" if image.format == "PNG" else ".jpg"
            image.load()
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise HTTPException(400, "Ожидается изображение PNG или JPEG") from error

    path = IMAGE_DIR / (uuid4().hex + suffix)
    created = False
    try:
        IMAGE_DIR.mkdir(parents=True, exist_ok=True)
        source.seek(0)
        with path.open("xb") as target:
            created = True
            copyfileobj(source, target)
    except OSError as error:
        if created:
            remove_image(path.name)
        raise HTTPException(503, "Не удалось сохранить изображение") from error
    return path.name


def image_digest(name):
    with (IMAGE_DIR / Path(name).name).open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


async def matching_images(database, todo_id, digest):
    # Old uploads predate image_hash. Cache their hashes on a successful edit.
    candidates = await database.scalars(
        select(models.Todo).where(
            models.Todo.id != todo_id, models.Todo.image_path.is_not(None),
            (models.Todo.image_hash == digest) | models.Todo.image_hash.is_(None)
        ).order_by(models.Todo.id)
    )
    matches = []
    for candidate in candidates:
        try:
            if candidate.image_hash is None:
                candidate.image_hash = await run_in_threadpool(image_digest, candidate.image_path)
            if candidate.image_hash == digest and (IMAGE_DIR / Path(candidate.image_path).name).is_file():
                matches.append(candidate.id)
        except FileNotFoundError:
            continue
    return matches


@app.get("/image/{todo_id}")
async def task_image(todo_id: int, database: AsyncSession = Depends(get_db)):
    todo = await database.get(models.Todo, todo_id)
    if not todo or not todo.image_path:
        raise HTTPException(404)
    path = IMAGE_DIR / Path(todo.image_path).name
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path)


async def edit_page(request, database, todo, error=None, status_code=200, matches=()):
    current_id = todo["id"] if isinstance(todo, dict) else todo.id
    images = await database.scalars(
        select(models.Todo.id).where(models.Todo.image_path.is_not(None),
                                     models.Todo.id != current_id)
        .order_by(models.Todo.id.desc())
    )
    return templates.TemplateResponse(
        request, "edit.html",
        {"todo": todo, "tags": models.Tags, "images": images.all(),
         "error": error, "matches": matches}, status_code=status_code)


def copy_image(name):
    try:
        with (IMAGE_DIR / Path(name).name).open("rb") as source:
            return save_image(source)
    except FileNotFoundError as error:
        raise HTTPException(404, "Изображение больше недоступно") from error


@app.get("/edit/{todo_id}")
async def todo_get(request: Request, todo_id: int, database: AsyncSession = Depends(get_db)):
    todo = await database.get(models.Todo, todo_id)
    if todo is None:
        raise HTTPException(404, "Task not found")
    return await edit_page(request, database, todo)


@app.post("/edit/{todo_id}")
async def todo_edit(
        request: Request,
        todo_id: int,
        task: str = Form(...),
        completed: bool = Form(False),
        tag: str = Form(None),
        image: UploadFile | None = None,
        reuse: int | None = Form(None, gt=0),
        database: AsyncSession = Depends(get_db)):
    """Edit todo
    """
    todo = await database.get(models.Todo, todo_id)
    if todo is None:
        raise HTTPException(404, "Task not found")
    if len(task) > TASK_MAX_LENGTH:
        # Keep the stored text in the form; the other fields show what was submitted
        shown = {"id": todo_id, "title": todo.title, "details": todo.details,
                 "completed": completed, "tag": tag, "image_path": todo.image_path}
        return await edit_page(request, database, shown, TASK_TOO_LONG_ERROR, 400)
    if reuse is not None and image and image.filename:
        return await edit_page(request, database, todo,
                               "Выберите один способ добавления изображения", 400)
    logger.info(f"Editting todo: {todo}")
    todo.title = task
    # FastAPI reads an empty form field as missing (fastapi/dependencies/utils.py), so
    # check the raw form: a missing details field keeps the stored text, an empty one clears it
    form = await request.form()
    if "details" in form:
        todo.details = form["details"]
    if completed and not todo.completed:
        todo.completed_at = models.utc_now()
    elif not completed:
        todo.completed_at = None
    todo.completed = completed
    todo.tag = tag
    previous = todo.image_path
    replacement = None
    if reuse is not None:
        source = await database.get(models.Todo, reuse)
        if not source or not source.image_path or reuse == todo_id:
            return await edit_page(request, database, todo, "Изображение недоступно", 404)
        replacement = await run_in_threadpool(copy_image, source.image_path)
    elif image and image.filename:
        replacement = await run_in_threadpool(save_image, image.file)
    try:
        if replacement:
            digest = await run_in_threadpool(image_digest, replacement)
            matches = [] if reuse else await matching_images(database, todo_id, digest)
            if matches:
                remove_image(replacement)
                return await edit_page(
                    request, database, todo,
                    "Изображение уже используется. Выберите его из списка ниже.", 409, matches)
            # Only replace the image we read. A concurrent edit may already own the row.
            changed = await database.scalar(
                update(models.Todo)
                .where(models.Todo.id == todo_id, models.Todo.image_path == previous)
                .values(image_path=replacement, image_hash=digest)
                .returning(models.Todo.id)
                .execution_options(synchronize_session=False)
            )
            if changed is None:
                raise HTTPException(409, "Задача изменилась. Обновите страницу.")
        await database.commit()
    except Exception:
        remove_image(replacement)
        raise
    if replacement:
        remove_image(previous)
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/toggle/{todo_id}")
async def todo_toggle(request: Request, todo_id: int, database: AsyncSession = Depends(get_db)):
    """Switch todo between open and completed
    """
    todo = await database.get(models.Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    logger.info(f"Toggling todo: {todo}")
    if todo.completed:
        todo.completed = False
        todo.completed_at = None
    else:
        todo.completed = True
        todo.completed_at = models.utc_now()
    await database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/delete/{todo_id}")
async def todo_delete(request: Request, todo_id: int, database: AsyncSession = Depends(get_db)):
    """Delete todo
    """
    result = await database.execute(
        delete(models.Todo).where(models.Todo.id == todo_id).returning(models.Todo.image_path)
    )
    deleted = result.one_or_none()
    if deleted is None:
        raise HTTPException(status_code=404, detail="Task not found")
    await database.commit()
    remove_image(deleted.image_path)
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/delete-page")
async def todo_delete_page(
        request: Request,
        todo_ids: list[int] = Form(default=[]),
        skip: int = Form(0),
        limit: int = Form(5),
        database: AsyncSession = Depends(get_db)):
    """Delete the todos shown on one page
    """
    logger.info(f"Deleting todos: {todo_ids}")
    deleted = await database.scalars(
        delete(models.Todo).where(models.Todo.id.in_(todo_ids)).returning(models.Todo.image_path)
    )
    paths = deleted.all()
    await database.commit()
    for path in paths:
        remove_image(path)
    return RedirectResponse(url=f"{app.url_path_for('home')}?limit={limit}&skip={skip}",
        status_code=status.HTTP_303_SEE_OTHER)

@app.get("/visualize.png")
async def visualize(kind: str = "treemap", database: AsyncSession = Depends(get_db)):
    """Picture of the tasks: a treemap by tag, or a word cloud of the details
    """
    if kind == "treemap":
        rows = await database.execute(
            select(models.Todo.tag, func.count(models.Todo.id)).group_by(models.Todo.tag))
        counts = Counter()
        for tag, count in rows.all():
            counts[tag or NO_TAG_LABEL] += count
        picture = await asyncio.to_thread(treemap_png, counts)
    elif kind == "wordcloud":
        details = (await database.scalars(select(models.Todo.details))).all()
        picture = await asyncio.to_thread(word_cloud_png, [text for text in details if text])
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown kind")
    return Response(content=picture, media_type="image/png")
