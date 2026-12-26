"""Main of todo app
"""
import asyncio
import json
import math
import re
from io import BytesIO
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from starlette.concurrency import run_in_threadpool
import os
import random
from collections import Counter
from contextlib import asynccontextmanager

from loguru import logger

from fastapi import UploadFile, FastAPI, Request, Depends, Form, status, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import init_db, get_db
import models
from xlsx_import import import_tasks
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
        skip: int = Form(0),
        limit: int = Form(5),
        database: AsyncSession = Depends(get_db)):
    """Delete the todos shown on one page
    """
    logger.info(f"Deleting todos: {todo_ids}")
    await database.execute(delete(models.Todo).where(models.Todo.id.in_(todo_ids)))
    await database.commit()
    return RedirectResponse(url=f"{app.url_path_for('home')}?limit={limit}&skip={skip}",
        status_code=status.HTTP_303_SEE_OTHER)


EXPORT_COLUMNS = ("id", "title", "details", "completed", "tag", "created_at", "completed_at")
INVALID_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def build_workbook(todos):
    # Validate before opening a streaming worksheet. openpyxl silently truncates long strings.
    for todo in todos:
        for column, value in zip(EXPORT_COLUMNS, todo):
            if not isinstance(value, str):
                continue
            if len(value) > 32767 or INVALID_XML.search(value):
                raise HTTPException(
                    422, f"Задача {todo.id}, поле {column}: для XLSX допустимо до 32767 "
                    "символов без запрещённых в XML знаков."
                )

    workbook = Workbook(write_only=True)
    sheet = workbook.create_sheet("Задачи")
    sheet.append(EXPORT_COLUMNS)
    for todo in todos:
        row = []
        for value in todo:
            cell = WriteOnlyCell(sheet, value=value)
            if isinstance(value, str):
                # Task text, including a leading "=", is always literal.
                cell.data_type = "s"
            row.append(cell)
        sheet.append(row)
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


@app.get("/export.xlsx")
async def export_tasks(database: AsyncSession = Depends(get_db)):
    todo = models.Todo
    rows = await database.execute(select(
        todo.id, todo.title, todo.details, todo.completed, todo.tag,
        todo.created_at, todo.completed_at,
    ).order_by(todo.id))
    data = await run_in_threadpool(build_workbook, rows.all())
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": 'attachment; filename="todos.xlsx"'})


@app.post("/import.xlsx")
async def import_xlsx(file: UploadFile, database: AsyncSession = Depends(get_db)):
    return {"imported": await import_tasks(file, database, EXPORT_COLUMNS)}


@app.get("/excel", include_in_schema=False)
async def legacy_excel_page(request: Request):
    return RedirectResponse(url=request.url.replace(path="/export"), status_code=307)


@app.get("/export")
async def excel_page(request: Request, imported: int | None = None):
    return templates.TemplateResponse(request, "excel.html", {"imported": imported})


@app.post("/excel", include_in_schema=False)
@app.post("/export")
async def excel_upload(request: Request, file: UploadFile | None = None,
                       database: AsyncSession = Depends(get_db)):
    try:
        if not file or not file.filename:
            raise HTTPException(422, "Выберите файл XLSX")
        count = await import_tasks(file, database, EXPORT_COLUMNS)
    except HTTPException as error:
        return templates.TemplateResponse(request, "excel.html", {"error": error.detail},
                                          status_code=error.status_code)
    return RedirectResponse(f"/export?imported={count}", status_code=303)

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
