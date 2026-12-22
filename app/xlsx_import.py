"""Validate a whole export before inserting any rows."""
from datetime import datetime
from io import BytesIO
from zipfile import ZipFile

from fastapi import HTTPException, UploadFile
from openpyxl import load_workbook
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from models import Tags, Todo

MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 10000


def parse_row(values, number, seen):
    key, title, details, done, tag, created, finished = values

    def require(condition, field):
        if not condition:
            raise HTTPException(422, f"Строка {number}: проверьте {field}")

    require(type(key) is int and 0 < key <= 2147483647 and key not in seen, "id")
    seen.add(key)
    require(isinstance(title, str) and title.strip() and len(title) <= 500, "title")
    require(details is None or isinstance(details, str), "details")
    require(isinstance(done, bool), "completed")
    require(tag in [item.value for item in Tags], "tag")
    require(isinstance(created, datetime), "created_at")
    if done:
        require(isinstance(finished, datetime) and finished >= created, "completed_at")
    else:
        require(finished is None, "completed_at")
    return Todo(id=key, title=title, details=details, completed=done, tag=tag,
                created_at=created, completed_at=finished)


def read_tasks(data, columns):
    try:
        with ZipFile(BytesIO(data)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 4 * MAX_BYTES:
                raise HTTPException(413, "Слишком большой архив XLSX")
        book = load_workbook(BytesIO(data), read_only=True, keep_links=False)
        try:
            if len(book.worksheets) != 1:
                raise HTTPException(422, "Ожидается один лист с задачами")
            sheet = book.worksheets[0]
            sheet.reset_dimensions()
            rows = sheet.iter_rows()
            if tuple(cell.value for cell in next(rows, ())) != columns:
                raise HTTPException(422, "Ожидаются столбцы: " + ", ".join(columns))
            tasks, seen = [], set()
            for number, row in enumerate(rows, 2):
                if number > MAX_ROWS + 1:
                    raise HTTPException(413, "Допускается до 10 000 задач")
                if not any(cell.value is not None for cell in row):
                    continue
                if len(row) > len(columns) or any(c.data_type in ("e", "f") for c in row):
                    raise HTTPException(422, f"Строка {number}: лишние поля, ошибка или формула")
                values = [cell.value for cell in row] + [None] * (len(columns) - len(row))
                tasks.append(parse_row(values, number, seen))
            return tasks
        finally:
            book.close()
    except HTTPException:
        raise
    except Exception as error:
        # ZIP, XML and workbook parsers report different errors for broken files.
        raise HTTPException(422, "Не удалось прочитать файл XLSX") from error


async def import_tasks(file: UploadFile, database, columns):
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Размер файла превышает 8 МБ")
    tasks = await run_in_threadpool(read_tasks, data, columns)
    database.add_all(tasks)
    try:
        await database.commit()
    except IntegrityError as error:
        await database.rollback()
        raise HTTPException(409, "Задача с таким ID уже существует") from error
    return len(tasks)
