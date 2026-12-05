"""Main of todo app
"""
import math
import random
from loguru import logger

from fastapi import FastAPI, Request, Depends, Form, status, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from database import init_db, get_db, Session
import models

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

init_db()

# pylint: disable=invalid-name
templates = Jinja2Templates(directory="templates")

app = FastAPI()

logger = logger.opt(colors=True)
# pylint: enable=invalid-name

app.mount("/static", StaticFiles(directory="static"), name="static")

def render_index(request: Request, database: Session, limit: int, skip: int,
        error: str = None, status_code: int = status.HTTP_200_OK):
    """Render the main page with todo list, optionally with an error message
    """
    count = database.query(models.Todo)\
        .count()
    pages = math.ceil(count / limit)

    if skip > pages:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No such page")

    todos = database.query(models.Todo)\
        .order_by(models.Todo.id.desc()).offset(skip*limit).limit(limit).all()
    return templates.TemplateResponse("index.html",
        {"request": request, "todos": todos, "page": skip, "pages": pages, "limit": limit,
         "error": error},
        status_code=status_code)

@app.get("/")
async def home(request: Request, database: Session = Depends(get_db),
    limit: int = 5, skip: int = 0):
    """Main page with todo list
    """
    logger.info("In home")
    return render_index(request, database, limit, skip)

@app.post("/add")
async def todo_add(request: Request, task: str = Form(...), database: Session = Depends(get_db)):
    """Add new todo
    """
    if not task.strip():
        return render_index(request, database, limit=5, skip=0,
            error="Задача не может быть пустой",
            status_code=status.HTTP_400_BAD_REQUEST)
    if len(task) > TASK_MAX_LENGTH:
        return render_index(request, database, limit=5, skip=0,
            error=TASK_TOO_LONG_ERROR,
            status_code=status.HTTP_400_BAD_REQUEST)
    todo = models.Todo(task=task)
    logger.info(f"Creating todo: {todo}")
    database.add(todo)
    database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/generate")
async def todo_generate(request: Request, database: Session = Depends(get_db)):
    """Add 10 todos with random tasks
    """
    tasks = random.sample(RANDOM_TASKS, 10)
    logger.info(f"Generating random todos: {tasks}")
    database.add_all([models.Todo(task=task) for task in tasks])
    database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.get("/edit/{todo_id}")
async def todo_get(request: Request, todo_id: int, database: Session = Depends(get_db)):
    """Get todo
    """
    todo = database.query(models.Todo).filter(models.Todo.id == todo_id).first()
    logger.info(f"Getting todo: {todo}")
    logger.info(f"{todo.tag}")
    return templates.TemplateResponse("edit.html", {"request": request, "todo": todo, "tags": models.Tags})

@app.post("/edit/{todo_id}")
async def todo_edit(
        request: Request,
        todo_id: int,
        task: str = Form(...),
        completed: bool = Form(False),
        tag: str = Form(None),
        database: Session = Depends(get_db)):
    """Edit todo
    """
    todo = database.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if len(task) > TASK_MAX_LENGTH:
        # Keep the stored text in the form; the other fields show what was submitted
        shown = {"id": todo_id, "task": todo.task, "completed": completed, "tag": tag}
        return templates.TemplateResponse("edit.html",
            {"request": request, "todo": shown, "tags": models.Tags, "error": TASK_TOO_LONG_ERROR},
            status_code=status.HTTP_400_BAD_REQUEST)
    logger.info(f"Editting todo: {todo}")
    todo.task = task
    if completed and not todo.completed:
        todo.completed_at = models.utc_now()
    elif not completed:
        todo.completed_at = None
    todo.completed = completed
    todo.tag = tag
    database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.get("/delete/{todo_id}")
async def todo_delete(request: Request, todo_id: int, database: Session = Depends(get_db)):
    """Delete todo
    """
    todo = database.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    logger.info(f"Deleting todo: {todo}")
    database.delete(todo)
    database.commit()
    return RedirectResponse(url=app.url_path_for("home"), status_code=status.HTTP_303_SEE_OTHER)

@app.post("/delete-page")
async def todo_delete_page(
        request: Request,
        todo_ids: list[int] = Form(default=[]),
        skip: int = Form(0),
        limit: int = Form(5),
        database: Session = Depends(get_db)):
    """Delete the todos shown on one page
    """
    logger.info(f"Deleting todos: {todo_ids}")
    database.query(models.Todo).filter(models.Todo.id.in_(todo_ids)).delete()
    database.commit()
    return RedirectResponse(url=f"{app.url_path_for('home')}?limit={limit}&skip={skip}",
        status_code=status.HTTP_303_SEE_OTHER)
