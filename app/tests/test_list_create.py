"""Run from /code/app with python -m unittest discover -s tests."""
import unittest
from contextlib import asynccontextmanager
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

import database
from main import app


class ListAndCreateTests(unittest.TestCase):
    def setUp(self):
        engine = create_async_engine("sqlite+aiosqlite://")
        self.enterContext(patch.object(database, "ENGINE", engine))
        self.enterContext(patch.object(database, "SESSIONLOCAL",
                                       async_sessionmaker(engine, expire_on_commit=False)))
        original = app.router.lifespan_context

        @asynccontextmanager
        async def lifespan(application):
            try:
                async with original(application):
                    yield
            finally:
                await engine.dispose()

        self.enterContext(patch.object(app.router, "lifespan_context", lifespan))
        self.client = self.enterContext(TestClient(app))

    def test_create_and_escape_text(self):
        response = self.client.post("/add", data={"task": "<b>text</b>"}, follow_redirects=False)
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["location"], "/list")
        page = self.client.get("/list")
        self.assertEqual(page.status_code, 200)
        self.assertIn("&lt;b&gt;text&lt;/b&gt;", page.text)
        self.assertNotIn("<b>text</b>", page.text)

    def test_pages_newest_first(self):
        for title in ("first-task", "middle-task", "last-task"):
            self.client.post("/add", data={"task": title})
        first = self.client.get("/list?limit=2").text
        self.assertIn("middle-task", first)
        self.assertLess(first.index("last-task"), first.index("middle-task"))
        self.assertNotIn("first-task", first)
        second = self.client.get("/list?limit=2&skip=1").text
        self.assertIn("first-task", second)
        self.assertNotIn("middle-task", second)
        self.assertNotIn("last-task", second)

    def test_invalid_input_and_length_boundary(self):
        for data, code in (({}, 422), ({"task": "   "}, 400), ({"task": "я" * 501}, 400)):
            with self.subTest(data=data):
                self.assertEqual(self.client.post("/add", data=data).status_code, code)
        self.assertNotIn('class="task"', self.client.get("/list").text)
        title = "я" * 500
        self.assertIn(title, self.client.post("/add", data={"task": title}).text)
