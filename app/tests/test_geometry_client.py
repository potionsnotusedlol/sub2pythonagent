import asyncio
import os
import unittest
from struct import pack

from geometry_client import GeometryClient, GeometryError, encode_object


class GeometryTests(unittest.IsolatedAsyncioTestCase):
    def test_invalid_objects(self):
        for obj in ({"type": "point", "x": float("nan"), "y": 1},
                    {"type": "point", "x": 10**400, "y": 1},
                    {"type": "circle", "x": 1, "y": 2, "radius": -1},
                    {"type": "path", "points": []},
                    {"type": "path", "points": [(1, 2)], "pointCount": 201}):
            with self.assertRaises(ValueError):
                encode_object(obj)

    async def test_invalid_acknowledgement(self):
        async def respond(reader, writer):
            await reader.readexactly(24)
            writer.write(reply)
            await writer.drain()
            writer.close()
            await writer.wait_closed()

        async with await asyncio.start_server(respond, "127.0.0.1", 0) as server:
            api = GeometryClient("127.0.0.1", server.sockets[0].getsockname()[1])
            for reply in (pack(">ii", 1, 0), pack(">ii", 0, 1), b""):
                with self.assertRaises((GeometryError, asyncio.IncompleteReadError)):
                    await api.add_object({"type": "point", "x": 3, "y": -2})

    @unittest.skipUnless(os.getenv("PZ8_TEST") == "1", "requires an empty disposable PZ8 server")
    async def test_pz8_round_trip(self):
        api = GeometryClient("127.0.0.1")
        self.assertEqual(await api.list_objects(), [])
        shapes = [{"type": "point", "x": 3, "y": -2},
                  {"type": "circle", "x": 1, "y": 2, "radius": 4.5},
                  {"type": "path", "points": [(0, 0), (1, 2)]}]
        for shape in shapes:
            await api.add_object(shape)
        objects = await api.list_objects()
        for expected, actual in zip(shapes, objects, strict=True):
            self.assertIsInstance(actual["id"], int)
            for field, value in expected.items():
                self.assertEqual(actual[field], value)

        # A collection larger than the UI page must still arrive in full.
        for x in range(25):
            await api.add_object({"type": "point", "x": x, "y": 0})
        self.assertEqual(len(await api.list_objects()), 28)
