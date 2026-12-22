"""PZ8 GeometryWire client for the geometric objects displayed by #91."""
import asyncio
import math
from struct import Struct

from geometry_wire import HEADER, INTEGER, MAX_PAYLOAD, POINT, GeometryError, read_geometry

# GeometryWire.Command ordinals and GeometryWire.MAX_MANUAL_PATH_POINTS.
ADD_POINT, ADD_CIRCLE, ADD_PATH = 1, 2, 9
CIRCLE = Struct(">ddd")
MAX_POINTS = (MAX_PAYLOAD - 28) // POINT.size


def number(value):
    if type(value) not in (int, float) or not -math.inf < value < math.inf:
        raise ValueError("Expected a finite coordinate or radius")
    try:
        return float(value)
    except OverflowError as exc:
        raise ValueError("Number outside the Java double range") from exc


def encode_object(obj):
    match obj:
        case {"type": "point", "x": x, "y": y}:
            return ADD_POINT, POINT.pack(number(x), number(y))
        case {"type": "circle", "x": x, "y": y, "radius": radius}:
            radius = number(radius)
            if radius < 0:
                raise ValueError("Negative radius")
            return ADD_CIRCLE, CIRCLE.pack(number(x), number(y), radius)
        case {"type": "path", "points": list(points)}:
            if not 1 <= len(points) <= MAX_POINTS or obj.get("pointCount", len(points)) != len(points):
                raise ValueError("Expected a complete nonempty path within the PZ8 limit")
            payload = bytearray(INTEGER.pack(len(points)))
            for point in points:
                if not isinstance(point, (list, tuple)) or len(point) != 2:
                    raise ValueError("Expected an (x, y) pair")
                payload.extend(POINT.pack(number(point[0]), number(point[1])))
            return ADD_PATH, payload
        case _:
            raise ValueError("Expected a point, circle or path")


class GeometryClient:
    def __init__(self, host: str, port: int = 8080):
        if not host or not 1 <= port <= 65535:
            raise ValueError("Invalid PZ8 address")
        self.host = host
        self.port = port

    async def list_objects(self, *, page: int = 0, limit: int = 24):
        """Return (objects, total) with at most 200 preview vertices per path."""
        if page < 0 or limit < 1:
            raise ValueError("Invalid page or limit")
        return await read_geometry(self.host, self.port, page * limit, limit)

    async def add_object(self, obj: dict) -> None:
        command, payload = await asyncio.to_thread(encode_object, obj)
        async with asyncio.timeout(10):
            reader, writer = await asyncio.open_connection(self.host, self.port)
            try:
                writer.write(HEADER.pack(command, len(payload)))
                writer.write(payload)
                await writer.drain()
                reply = await reader.readexactly(HEADER.size)
                if HEADER.unpack(reply) != (0, 0):
                    raise GeometryError("PZ8 did not acknowledge creation")
            finally:
                writer.close()
                await writer.wait_closed()
