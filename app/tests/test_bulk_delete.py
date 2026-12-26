"""Run from /code/app with python -m unittest discover -s tests."""
from html import unescape
import re
import unittest
from contextlib import asynccontextmanager
from datetime import datetime
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

import database
from main import app
from models import Base, Todo


class BulkDeleteTests(unittest.TestCase):
    def setUp(self):
        engine = create_async_engine("sqlite+aiosqlite://")
        self.sessions = async_sessionmaker(engine)
        self.enterContext(patch.object(database, "SESSIONLOCAL", self.sessions))

        @asynccontextmanager
        async def lifespan(_app):
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            async with self.sessions.begin() as session:
                for key in (1, 3, 5, 6, 8, 9, 10):
                    session.add(Todo(id=key, title=f"task-{key}",
                                     tag="учёба" if key % 2 else "планы",
                                     created_at=datetime(2026, 12, key)))
                session.add(Todo(id=4, title="late", tag="учёба",
                                 created_at=datetime(2026, 12, 3, 23, 59, 59, 999999)))
            yield
            await engine.dispose()

        self.enterContext(patch.object(app.router, "lifespan_context", lifespan))
        self.client = self.enterContext(TestClient(app))
        self.path = "/bulk-delete"

    def ids(self):
        async def read_ids():
            async with self.sessions() as session:
                return list(await session.scalars(select(Todo.id).order_by(Todo.id)))
        return self.client.portal.call(read_ids)

    def preview(self, mode, first, last, count):
        before = self.ids()
        data = {"mode": mode, "first": first, "last": last}
        response = self.client.post(self.path, data=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn(f"<strong>{count}</strong>", response.text)
        self.assertEqual(self.ids(), before)
        token = re.search(r'name="preview" value="([a-f0-9]+)"', response.text)
        if not count:
            self.assertIsNone(token)
            return
        return dict(data, preview=token.group(1), confirm="on")

    def confirm(self, data, remaining):
        response = self.client.post(self.path, data=data, follow_redirects=False)
        self.assertEqual(response.status_code, 303)
        self.assertEqual(self.ids(), remaining)

    def test_form_round_trip_and_cancel(self):
        page = self.client.get("/?tag=учёба&limit=2&skip=1")
        action = unescape(re.search(r'action="(/bulk-delete[^"]*)"', page.text).group(1))
        preview = self.client.post(action, data={"mode": "position", "first": 2, "last": 3})
        self.assertIn("ID 5 · task-5", preview.text)
        back = unescape(re.search(r'href="([^"]+)">Вернуться', preview.text).group(1))
        self.assertIn("№3 · ID 4", self.client.get(back).text)
        self.assertEqual(len(self.ids()), 8)
        fields = dict(re.findall(r'type="hidden" name="([^"]+)" value="([^"]*)"', preview.text))
        result = self.client.post(action, data={**fields, "confirm": "on"})
        self.assertNotIn("skip", result.url.params)
        self.assertEqual(result.url.params["tag"], "учёба")
        self.assertEqual(self.ids(), [1, 3, 6, 8, 9, 10])

    def test_inclusive_ids_with_gaps(self):
        self.preview("id", 100, 101, 0)
        self.confirm(self.preview("id", 3, 6, 4), [1, 8, 9, 10])

    def test_last_day_includes_last_microsecond(self):
        self.confirm(self.preview("date", "2026-12-03", "2026-12-03", 2),
                     [1, 5, 6, 8, 9, 10])

    def test_positions_across_filtered_pages(self):
        query = "?tag=учёба&from=2026-12-02&to=2026-12-09&limit=2&skip=1"
        self.path += query
        page = self.client.get("/" + query)
        self.assertIn("№3 · ID 4", page.text)
        self.assertIn("№4 · ID 3", page.text)
        self.confirm(self.preview("position", 2, 3, 2), [1, 3, 6, 8, 9, 10])
        self.confirm(self.preview("position", 2, 100, 1), [1, 6, 8, 9, 10])

    @patch("main.PARTICIPANTS", {"p1": "Анна"})
    def test_filtered_delete_updates_global_completion_counts(self):
        self.client.post("/add", data={"task": "assigned", "author_id": "p1"})
        self.client.post("/toggle/11")
        self.client.post("/toggle/1")
        query = "?tag=учёба&limit=2"
        self.path += query
        page = self.client.get("/" + query).text
        self.assertIn("Анна — 1", page)
        self.assertIn("Без автора (выполнено) — 1", page)
        self.confirm(self.preview("id", 1, 11, 5), [6, 8, 10, 11])
        page = self.client.get("/" + query).text
        self.assertIn("Анна — 1", page)
        self.assertIn("Без автора (выполнено) — 0", page)

    def test_all_ignores_filters(self):
        self.path += "?tag=планы"
        self.confirm(self.preview("all", "", "", 8), [])

    def test_invalid_ranges(self):
        before = self.ids()
        for mode, low, high in (("id", 5, 1), ("position", 0, 3), ("id", 1, ""),
                                ("date", "2026-12-04", "2026-12-02"), ("date", "bad", ""),
                                ("unknown", 1, 2)):
            with self.subTest(mode=mode, low=low):
                data = {"mode": mode, "first": low, "last": high}
                self.assertEqual(self.client.post(self.path, data=data).status_code, 422)
        self.assertEqual(self.ids(), before)

    def test_stale_preview_and_missing_confirmation(self):
        data = self.preview("position", 1, 2, 2)
        for changes, code in (({"confirm": "off"}, 400), ({"preview": ""}, 400),
                              ({"mode": "all"}, 409)):
            response = self.client.post(self.path, data={**data, **changes})
            self.assertEqual(response.status_code, code)
        self.client.post("/add", data={"task": "new"})
        self.assertEqual(self.client.post(self.path, data=data).status_code, 409)
        self.assertEqual(len(self.ids()), 9)
