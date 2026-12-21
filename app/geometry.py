"""Read the Java collection and prepare text and diagram data for /java-app."""
import math
import os
from urllib.parse import urlsplit

import httpx

from java_client import JavaClient, JavaServiceError


# The participant's exact field names are still pending in #77.
EXAMPLES = (
    {"type": "circle", "radius": 5},
    {"type": "rectangle", "width": 8, "height": 5},
    {"type": "triangle", "base": 6, "height": 4},
    {"type": "square", "side": 4},
)
SHAPES = {
    "circle": ("Круг", "radius", "radius"),
    "rectangle": ("Прямоугольник", "width", "height"),
    "triangle": ("Треугольник", "base", "height"),
    "square": ("Квадрат", "side", "side"),
}
LABELS = {
    "radius": "Радиус", "width": "Ширина", "height": "Высота",
    "base": "Основание", "side": "Сторона", "color": "Цвет",
    "area": "Площадь", "perimeter": "Периметр",
}


def diagram(fields, width_key, height_key):
    """Scale to a 100 × 100 view box. Never put upstream strings into SVG."""
    width, height = fields.get(width_key), fields.get(height_key)
    for value in (width, height):
        if type(value) not in (int, float) or not 0 < value < math.inf:
            return None
    longest = max(width, height)
    w, h = width / longest * 80, height / longest * 80
    return {"x": (100 - w) / 2, "y": (100 - h) / 2, "w": w, "h": h}


def shape_card(obj):
    kind = str(obj.get("type") or obj.get("shapeType") or "").strip().lower()
    params = obj.get("parameters")
    fields = {k: v for k, v in obj.items() if k not in ("id", "type", "shapeType", "name")}
    if isinstance(params, dict):
        fields.pop("parameters")
        fields = {**params, **fields}
    label, preview = kind or "Фигура", None
    if kind in SHAPES:
        label, width_key, height_key = SHAPES[kind]
        preview = diagram(fields, width_key, height_key)
    return {
        "id": obj.get("id"), "name": obj.get("name"), "label": label,
        "kind": kind, "preview": preview,
        "details": [(LABELS.get(key, key), value) for key, value in fields.items()],
    }


def browser_url(url):
    try:
        target = urlsplit(url)
        if (target.scheme in ("https", "http") and target.hostname
                and target.port != 0 and target.username is None
                and not any(char.isspace() for char in target.netloc)):
            return url
    except ValueError:
        pass
    return None


async def geometry_context():
    collection = os.getenv("TODO_JAVA_COLLECTION_URL", "").strip()
    ui = os.getenv("TODO_JAVA_APP_URL", "").strip()
    context = {"url": browser_url(ui), "cards": [], "error": None, "demo": False, "embedded": False}
    if not collection:
        if ui:
            context["embedded"] = bool(context["url"])
            if not context["embedded"]:
                context["error"] = "Проверьте адрес Java-приложения в настройках сервера."
            return context
        context["demo"] = True
        objects = EXAMPLES
    else:
        try:
            async with httpx.AsyncClient(timeout=5.0, trust_env=False) as session:
                objects = await JavaClient(session, collection).list_objects()
        except (ValueError, httpx.InvalidURL):
            context["error"] = "Проверьте адрес коллекции фигур в настройках сервера."
            return context
        except JavaServiceError:
            context["error"] = "Не удалось получить фигуры из Java-приложения. Повторите попытку позже."
            return context

    context["cards"] = [shape_card(obj) for obj in objects]
    return context
