"""Main of todo app
"""
from urllib.parse import urlencode
from fastapi import Query
from datetime import date, datetime, time, timedelta
import asyncio
import json
import os
import random
from collections import Counter
from contextlib import asynccontextmanager

from loguru import logger

from fastapi import FastAPI, Request, Depends, Form, status, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, select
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

def creation_filters(from_value, to_value):
    """Normalise the same inclusive UTC interval for display and deletion."""
    try:
        start = date.fromisoformat(from_value) if from_value else None
        end = date.fromisoformat(to_value) if to_value else None
    except ValueError as error_date:
        raise HTTPException(422, "Некорректная дата") from error_date
    if not start:
        start, end = end, None
    if end and end < start:
        raise HTTPException(422, "Дата окончания раньше начала")
    filters = []
    if start:
        filters.append(models.Todo.created_at >= datetime.combine(start, time.min))
    if end and end < date.max:
        filters.append(models.Todo.created_at < datetime.combine(end + timedelta(days=1), time.min))
    return start, end, filters


async def render_index(request: Request, database: AsyncSession, limit: int, skip: int,
        error: str = None, status_code: int = status.HTTP_200_OK):
    """Render the main page with todo list, optionally with an error message
    """
    start, end, filters = creation_filters(
        request.query_params.get("from"), request.query_params.get("to")
    )
    count = await database.scalar(
        select(func.count()).select_from(models.Todo).where(*filters)
    )
    completed_unassigned = await database.scalar(
        select(func.count()).select_from(models.Todo).where(
            models.Todo.author_id.is_(None), models.Todo.completed.is_(True)
        )
    )
    pages = (count + limit - 1) // limit

    if skip >= max(1, pages):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No such page")

    todos = (await database.scalars(
        select(models.Todo).where(*filters).order_by(models.Todo.id.desc()).offset(skip*limit).limit(limit)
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
         "start": start, "end": end,
         "error": error, "completed_unassigned": completed_unassigned,
         "participants": PARTICIPANTS, "participant_summary": participant_summary},
        status_code=status_code)

@app.get("/")
async def home(request: Request, database: AsyncSession = Depends(get_db),
    limit: int = Query(5, ge=1, le=2**63 - 1), skip: int = Query(0, ge=0, le=2**63 - 1)):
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

@app.get("/edit/{todo_id}")
async def todo_get(request: Request, todo_id: int, database: AsyncSession = Depends(get_db)):
    """Get todo
    """
    todo = await database.get(models.Todo, todo_id)
    logger.info(f"Getting todo: {todo}")
    logger.info(f"{todo.tag}")
    return templates.TemplateResponse(request, "edit.html", {"todo": todo, "tags": models.Tags})

@app.post("/edit/{todo_id}")
async def todo_edit(
        request: Request,
        todo_id: int,
        task: str = Form(...),
        completed: bool = Form(False),
        tag: str = Form(None),
        database: AsyncSession = Depends(get_db)):
    """Edit todo
    """
    todo = await database.get(models.Todo, todo_id)
    if len(task) > TASK_MAX_LENGTH:
        # Keep the stored text in the form; the other fields show what was submitted
        shown = {"id": todo_id, "title": todo.title, "details": todo.details,
                 "completed": completed, "tag": tag}
        return templates.TemplateResponse(request, "edit.html",
            {"todo": shown, "tags": models.Tags, "error": TASK_TOO_LONG_ERROR},
            status_code=status.HTTP_400_BAD_REQUEST)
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
    await database.commit()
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
    todo = await database.get(models.Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    logger.info(f"Deleting todo: {todo}")
    await database.delete(todo)
    await database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/delete-page")
async def todo_delete_page(
        request: Request,
        todo_ids: list[int] = Form(default=[]),
        skip: int = Form(0, ge=0, le=2**63 - 1),
        limit: int = Form(5, ge=1, le=2**63 - 1),
        from_value: str = Form("", alias="from"),
        to_value: str = Form("", alias="to"),
        database: AsyncSession = Depends(get_db)):
    """Reject stale selections and return to a valid page of the filtered list."""
    start, end, filters = creation_filters(from_value, to_value)
    if skip * limit > 2**63 - 1:
        raise HTTPException(422, "Слишком большой номер страницы")
    todo = models.Todo
    visible = (await database.scalars(
        select(todo.id).where(*filters).order_by(todo.id.desc())
        .offset(skip * limit).limit(limit)
    )).all()
    if not visible or sorted(visible) != sorted(todo_ids):
        raise HTTPException(409, "Список изменился. Обновите страницу.")
    deleted = (await database.scalars(
        delete(todo).where(*filters, todo.id.in_(visible)).returning(todo.id)
    )).all()
    if sorted(deleted) != sorted(visible):
        await database.rollback()
        raise HTTPException(409, "Список изменился. Обновите страницу.")
    count = await database.scalar(select(func.count()).select_from(todo).where(*filters))
    skip = min(skip, max(0, (count - 1) // limit))
    params = [("limit", limit), ("skip", skip)]
    if start:
        params.append(("from", start.isoformat()))
    if end:
        params.append(("to", end.isoformat()))
    await database.commit()
    return RedirectResponse(f"{app.url_path_for('home')}?{urlencode(params)}",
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
