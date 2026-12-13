"""Run with python -m unittest discover -s tests from /code/app in Docker."""
import unittest
from unittest.mock import patch

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from database import get_db
from main import app
from models import Base, Todo


class DatabaseCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        self.addAsyncCleanup(engine.dispose)
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        self.sessions = async_sessionmaker(engine, expire_on_commit=False)

        async def test_database():
            async with self.sessions() as session:
                yield session

        app.dependency_overrides[get_db] = test_database
        self.addCleanup(app.dependency_overrides.pop, get_db)
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                        base_url="http://test")
        self.addAsyncCleanup(self.client.aclose)

    async def rows(self):
        async with self.sessions() as session:
            return (await session.scalars(select(Todo).order_by(Todo.id))).all()


class TaskTests(DatabaseCase):
    async def test_edit(self):
        await self.client.post("/add", data={"task": "before"})
        before, = await self.rows()
        response = await self.client.post(f"/edit/{before.id}", data={
            "task": "after", "details": "notes", "tag": "учёба", "completed": "on",
        })
        self.assertEqual(response.status_code, 303)
        after, = await self.rows()
        self.assertEqual((after.title, after.details, after.tag), ("after", "notes", "учёба"))
        self.assertEqual(before.created_at, after.created_at)
        self.assertTrue(after.completed)
        self.assertIsNotNone(after.completed_at)
        await self.client.post(f"/edit/{after.id}", data={"task": "open", "details": ""})
        opened, = await self.rows()
        self.assertFalse(opened.completed)
        self.assertIsNone(opened.completed_at)
        self.assertEqual(opened.details, "")

    async def test_invalid_edit_keeps_task(self):
        await self.client.post("/add", data={"task": "before"})
        response = await self.client.post("/edit/1", data={"task": "x" * 501})
        self.assertEqual(response.status_code, 400)
        task, = await self.rows()
        self.assertEqual(task.title, "before")


class ImportTests(DatabaseCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        methods = {method for route in app.routes if route.path == "/import_issues"
                   for method in route.methods}
        if not {"GET", "POST"} <= methods:
            raise AssertionError("Issue #90 requires GET and POST /import_issues")

    async def submit_import(self, handler):
        transport = httpx.MockTransport(handler)
        client = httpx.AsyncClient(transport=transport)
        with patch("issue_import.httpx.AsyncClient", return_value=client):
            return await self.client.post("/import_issues", data={
                "url": "https://gitlab.com/group/demo", "token": "test-key",
            })

    async def test_import_pages(self):
        page = await self.client.get("/import_issues")
        self.assertEqual(page.status_code, 200)
        self.assertIn('type="password"', page.text)

        def reply(request):
            self.assertEqual(request.headers["PRIVATE-TOKEN"], "test-key")
            number = request.url.params["page"]
            issue = {"title": number, "description": "d" * 600 if number == "1" else None,
                     "created_at": "2026-01-01T04:05:06+03:00"}
            return httpx.Response(200, json=[issue],
                                  headers={"X-Next-Page": "2" if number == "1" else ""})

        response = await self.submit_import(reply)
        self.assertEqual(response.status_code, 303)
        first, second = await self.rows()
        self.assertEqual((first.title, second.title), ("1", "2"))
        self.assertEqual(first.details, "d" * 500)
        self.assertEqual(second.details, "")
        self.assertEqual(first.created_at.isoformat(), "2026-01-01T01:05:06")

    async def test_failed_second_page_is_atomic(self):
        def reply(request):
            if request.url.params["page"] == "1":
                return httpx.Response(200, json=[{"title": "first", "created_at": "2026-01-01T00:00:00Z"}],
                                      headers={"X-Next-Page": "2"})
            return httpx.Response(403)

        response = await self.submit_import(reply)
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("test-key", response.text)
        self.assertEqual(await self.rows(), [])

    async def test_description_boundaries(self):
        descriptions = ["я" * n for n in (499, 500, 501)] + ["", None]

        def reply(request):
            return httpx.Response(200, json=[
                {"title": str(i), "description": text, "created_at": "2026-01-01T00:00:00Z"}
                for i, text in enumerate(descriptions)
            ])

        response = await self.submit_import(reply)
        self.assertEqual(response.status_code, 303)
        self.assertEqual([task.details for task in await self.rows()],
                         ["я" * 499, "я" * 500, "я" * 500, "", ""])

    async def test_invalid_description_rejects_batch(self):
        def reply(request):
            issue = {"title": "first", "created_at": "2026-01-01T00:00:00Z"}
            return httpx.Response(200, json=[issue, {**issue, "description": False}])

        response = await self.submit_import(reply)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(await self.rows(), [])
