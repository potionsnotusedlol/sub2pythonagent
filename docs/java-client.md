# Клиент Java-приложения

## Геометрия ПЗ8

[Сервер ПЗ8](https://gitlab.com/Vasya_Samosval22/java-for-python) принимает бинарные команды
GeometryWire по TCP на порту 8080. Задайте `TODO_JAVA_HOST` равным имени контейнера сервера
в общей сети Docker. Сервер должен слушать доступный клиенту интерфейс.
Пример для асинхронного обработчика страницы #91

```python
import os
from geometry_client import GeometryClient

api = GeometryClient(os.environ["TODO_JAVA_HOST"], int(os.getenv("TODO_JAVA_PORT", "8080")))
await api.add_object({"type": "point", "x": 3, "y": -2})
await api.add_object({"type": "circle", "x": 1, "y": 2, "radius": 4.5})
await api.add_object({"type": "path", "points": [(0, 0), (1, 2)]})
objects = await api.list_objects()
```

При добавлении сервер подтверждает запись без ID. Пример объекта после чтения
`{"type":"point","id":1,"x":3.0,"y":-2.0}`. Это представление для Python и страницы #91.
Клиент возвращает все объекты одним списком. Для пути возвращаются
`producerId`, полное число вершин `pointCount` и до 200 точек для схемы.
При добавлении ручного пути нужны все вершины. Ошибки входных данных вызывают
`ValueError`, ошибки протокола — `GeometryError`, сбои связи — `OSError` или
`asyncio.IncompleteReadError`.

Для проверки в Docker запустите в одном контейнере ПЗ8 с пустой временной базой
на 127.0.0.1:8080 и из /code/app выполните
`PZ8_TEST=1 python -m unittest discover -s tests -v`. Тест записывает три объекта.

## HTTP-коллекции

Внутри асинхронного обработчика передайте полный URL коллекции из конфигурации сервера.
Пример вызова из приложения в Docker

```python
import os
import httpx
from java_client import JavaClient

async with httpx.AsyncClient(timeout=10) as session:
    api = JavaClient(session, os.environ["TODO_JAVA_COLLECTION_URL"])
    objects = await api.list_objects()
    created = await api.add_object({"name": "Пример"})
```

GET принимает массив объектов или страницу с полем `content`. POST отправляет объект
в формате JSON и возвращает созданный объект либо `None` при пустом ответе.
Поля зависят от выбранного сервиса. При необходимости задайте авторизацию
в сессии. Ошибки сети, HTTP и формата ответа приводят к `JavaServiceError`.
