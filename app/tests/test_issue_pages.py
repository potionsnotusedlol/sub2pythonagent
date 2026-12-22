"""Offline GitLab pagination checks."""
import unittest
from unittest.mock import patch

import httpx

from issue_import import load_issues


def batch(start, count):
    return [{"id": i, "title": str(i), "created_at": "2026-01-01T00:00:00Z"}
            for i in range(start, start + count)]


class IssuePages(unittest.IsolatedAsyncioTestCase):
    async def fetch(self, responses):
        pages = []

        def respond(request):
            self.assertEqual(request.url.host, "gitlab.com")
            self.assertEqual(request.headers["PRIVATE-TOKEN"], "sample")
            pages.append(int(request.url.params["page"]))
            return responses[len(pages) - 1]

        client = httpx.AsyncClient(transport=httpx.MockTransport(respond))
        with patch("issue_import.httpx.AsyncClient", return_value=client):
            tasks = await load_issues("https://gitlab.com/group/name", "sample")
        self.assertEqual(pages, list(range(1, len(responses) + 1)))
        return [task.title for task in tasks]

    async def test_header_and_fallback(self):
        for headers in ({"X-Next-Page": "2"}, {}):
            titles = await self.fetch([httpx.Response(200, json=batch(1, 100), headers=headers),
                                       httpx.Response(200, json=batch(101, 1))])
            self.assertEqual(titles, list(map(str, range(1, 102))))
        exact = await self.fetch([httpx.Response(200, json=batch(1, 100)),
                                  httpx.Response(200, json=[])])
        self.assertEqual(len(exact), 100)

    async def test_link_on_short_page(self):
        headers = {"Link": '<https://other.invalid/issues?page=2>; rel="next"'}
        titles = await self.fetch([httpx.Response(200, json=batch(1, 1), headers=headers),
                                   httpx.Response(200, json=batch(2, 1))])
        self.assertEqual(titles, ["1", "2"])

    async def test_abort_without_returning_a_partial_batch(self):
        for page in ("1", "3", "bad"):
            with self.assertRaises(ValueError):
                await self.fetch([httpx.Response(200, json=batch(1, 1),
                                                 headers={"X-Next-Page": page})])
        for response in (httpx.Response(500), httpx.Response(200, json=batch(1, 1))):
            with self.assertRaises(ValueError):
                await self.fetch([httpx.Response(200, json=batch(1, 100)), response])
