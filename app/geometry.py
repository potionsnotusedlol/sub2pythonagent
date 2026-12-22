"""Read the Java collection and prepare text and diagram data for /java-app."""
import asyncio
import math
import os
from urllib.parse import urlsplit

import httpx

from geometry_wire import GeometryError, read_geometry
from java_client import JavaClient, JavaServiceError


PAGE_SIZE = 24
EXAMPLES = (
    {"type": "point", "id": 1, "x": 3, "y": -2},
    {"type": "circle", "id": 1, "x": 2, "y": 1, "radius": 5},
    {"type": "path", "id": 1, "producerId": 0, "pointCount": 5,
     "points": [(0, 0), (1, 3), (3, 1), (4, 4), (6, 2)]},
)
SHAPES = {
    "circle": ("Окружность", "radius", "radius"),
    "rectangle": ("Прямоугольник", "width", "height"),
    "triangle": ("Треугольник", "base", "height"),
    "square": ("Квадрат", "side", "side"),
}
LABELS = {
    "x": "X", "y": "Y", "radius": "Радиус", "width": "Ширина", "height": "Высота",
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


def position(point):
    return f"({point[0]:g}, {point[1]:g})"


def path_card(obj):
    points = obj["points"]
    # Normalise before subtraction so even extreme finite coordinates fit.
    scale = max(abs(v) for point in points for v in point) or 1
    xs, ys = zip(*((x / scale, y / scale) for x, y in points))
    left, bottom = min(xs), min(ys)
    width, height = max(xs) - left, max(ys) - bottom
    factor = 80 / (max(width, height) or 1)
    line = [(50 + (x - left - width / 2) * factor,
             50 - (y - bottom - height / 2) * factor) for x, y in zip(xs, ys)]
    details = [("Точек", obj["pointCount"]), ("Начало", position(points[0])),
               ("Конец", position(points[-1])), ("Генератор", obj["producerId"] or "Вручную")]
    if len(points) < obj["pointCount"]:
        details.append(("На схеме", f"{len(points)} точек"))
    return {"id": obj["id"], "label": "Путь", "kind": "path", "details": details,
            "preview": {"line": " ".join(f"{x:.2f},{y:.2f}" for x, y in line),
                        "first": line[0], "last": line[-1]}}


def shape_card(obj):
    kind = str(obj.get("type") or obj.get("shapeType") or "").strip().lower()
    params = obj.get("parameters")
    fields = {k: v for k, v in obj.items() if k not in ("id", "type", "shapeType", "name")}
    if isinstance(params, dict):
        fields.pop("parameters")
        fields = {**params, **fields}
    label, preview = kind or "Фигура", None
    if kind == "point":
        label = "Точка"
        if all(type(fields.get(k)) in (int, float) and -math.inf < fields[k] < math.inf
               for k in ("x", "y")):
            scale = max(abs(fields["x"]), abs(fields["y"])) or 1
            preview = {"x": 50 + fields["x"] / scale * 38,
                       "y": 50 - fields["y"] / scale * 38}
    elif kind == "circle" and type(fields.get("radius")) in (int, float) and fields["radius"] == 0:
        label, preview = "Окружность", {"zero": True}
    elif kind in SHAPES:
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


async def geometry_context(skip=0):
    host = os.getenv("TODO_JAVA_HOST", "").strip()
    collection = os.getenv("TODO_JAVA_COLLECTION_URL", "").strip()
    ui = os.getenv("TODO_JAVA_APP_URL", "").strip()
    context = {"url": browser_url(ui), "cards": [], "error": None,
               "demo": False, "embedded": False, "skip": skip}
    offset = skip * PAGE_SIZE
    if host:
        try:
            port = int(os.getenv("TODO_JAVA_PORT", "8080"))
            if not 1 <= port <= 65535:
                raise ValueError
            objects, total = await read_geometry(host, port, offset, PAGE_SIZE)
        except ValueError:
            context["error"] = "Проверьте адрес и порт сервера ПЗ8."
            return context
        except (OSError, asyncio.IncompleteReadError):
            context["error"] = "Сервер ПЗ8 недоступен или соединение прервано."
            return context
        except GeometryError:
            context["error"] = "Не удалось прочитать данные ПЗ8. Проверьте протокол и порт."
            return context
    elif collection:
        try:
            async with httpx.AsyncClient(timeout=5.0, trust_env=False) as session:
                objects = await JavaClient(session, collection).list_objects()
        except (ValueError, httpx.InvalidURL):
            context["error"] = "Проверьте адрес коллекции фигур в настройках сервера."
            return context
        except JavaServiceError:
            context["error"] = "Не удалось получить фигуры из Java-приложения."
            return context
        total = len(objects)
        objects = objects[offset:offset + PAGE_SIZE]
    elif ui:
        context["embedded"] = bool(context["url"])
        if not context["embedded"]:
            context["error"] = "Проверьте адрес Java-приложения в настройках сервера."
        return context
    else:
        context["demo"] = True
        objects, total = EXAMPLES, len(EXAMPLES)
        offset = context["skip"] = 0

    context.update(total=total, start=offset + 1, end=offset + len(objects))
    context["cards"] = [
        path_card(obj) if (host or context["demo"]) and obj["type"] == "path"
        else shape_card(obj) for obj in objects
    ]
    return context
