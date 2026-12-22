"""List ordering and range selection shared by the list and deletion preview."""
from datetime import date, datetime, time, timedelta
from hashlib import sha256
import hmac
import secrets

from fastapi import HTTPException
from sqlalchemy import select

from models import Tags, Todo

# A restart invalidates pending previews. The user can always request a new one.
_PREVIEW_KEY = secrets.token_bytes(32)


def date_filters(start, end):
    filters = [Todo.created_at >= datetime.combine(start, time.min)]
    if end and end < date.max:
        filters.append(Todo.created_at < datetime.combine(end + timedelta(days=1), time.min))
    return filters


def listed_tasks(params):
    query = select(Todo).order_by(Todo.id.desc())
    try:
        tags = [Tags(value) for value in params.getlist("tag")]
        start = date.fromisoformat(params["from"]) if params.get("from") else None
        end = date.fromisoformat(params["to"]) if params.get("to") else None
    except ValueError as error:
        raise HTTPException(422, "Некорректный фильтр списка") from error
    if tags:
        query = query.where(Todo.tag.in_(tags))
    if start or end:
        # A single date in either field means "from" in #93.
        if not start:
            start, end = end, None
        if end and end < start:
            raise HTTPException(422, "Дата окончания раньше начала")
        query = query.where(*date_filters(start, end))
    return query


def selection(params, mode, first, last):
    if mode == "all":
        return select(Todo).order_by(Todo.id.desc()), "Все задачи, включая скрытые фильтрами"
    query = listed_tasks(params)
    if mode == "date":
        try:
            start, end = date.fromisoformat(first), date.fromisoformat(last)
        except ValueError as error:
            raise ValueError("Укажите обе даты") from error
        if end < start:
            raise ValueError("Конечная дата раньше начальной")
        return query.where(*date_filters(start, end)), f"Созданы с {start} по {end} (UTC)"
    if mode not in ("id", "position"):
        raise ValueError("Выберите способ удаления")
    if not all(value.isdecimal() and len(value) <= 19 for value in (first, last)):
        raise ValueError("Укажите две положительные целые границы")
    low, high = int(first), int(last)
    if not 1 <= low <= high < 2**63:
        raise ValueError("Проверьте границы диапазона и их порядок")
    if mode == "id":
        return query.where(Todo.id.between(low, high)), f"ID от {low} до {high}"
    return query.offset(low - 1).limit(high - low + 1), f"Позиции от {low} до {high}"


def preview_signature(mode, first, last, rows):
    signature = hmac.new(_PREVIEW_KEY, digestmod=sha256)
    signature.update(repr((mode, first, last)).encode())
    for row in rows:
        signature.update(repr(tuple(row)).encode())
    return signature.hexdigest()
