import json
import unittest

import httpx

from java_client import JavaClient, JavaServiceError


class JavaClientTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        session = httpx.AsyncClient(transport=httpx.MockTransport(self.respond))
        self.addAsyncCleanup(session.aclose)
        self.api = JavaClient(session, "http://java:8080/items")

    def respond(self, request):
        self.assertEqual(request.url.path, "/items")
        self.request = request
        if isinstance(self.response, Exception):
            raise self.response
        return self.response

    async def test_list(self):
        for body in ([{"id": 1}], {"content": [{"id": 1}]}):
            self.response = httpx.Response(200, json=body)
            self.assertEqual(await self.api.list_objects(page=0, limit=5), [{"id": 1}])
            self.assertEqual(self.request.method, "GET")
            self.assertEqual(dict(self.request.url.params), {"page": "0", "limit": "5"})

    async def test_create(self):
        self.response = httpx.Response(201, json={"id": 4})
        self.assertEqual(await self.api.add_object({"name": "Тест"}), {"id": 4})
        self.assertEqual(self.request.method, "POST")
        self.assertEqual(json.loads(self.request.content), {"name": "Тест"})
        self.response = httpx.Response(204)
        self.assertIsNone(await self.api.add_object({}))

    async def test_errors(self):
        for response in (httpx.Response(500), httpx.Response(200, text="oops"),
                         httpx.Response(200, json=[1]), httpx.ReadTimeout("timeout")):
            self.response = response
            with self.assertRaises(JavaServiceError):
                await self.api.list_objects()
