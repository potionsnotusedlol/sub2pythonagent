"""Read-only client for PZ8 GeometryWire, using Java DataOutputStream byte order."""
import asyncio
import math
from struct import Struct


HEADER = Struct(">ii")
INTEGER = Struct(">i")
POINT = Struct(">dd")
POINT_ENTRY = Struct(">qdd")
CIRCLE_ENTRY = Struct(">qddd")
PATH_HEADER = Struct(">qii")
MAX_PAYLOAD = 64 * 1024 * 1024
PREVIEW_POINTS = 200

# GeometryWire.Command.EXPORT, payload length, ListType.ALL.ordinal() + 1,
# GeometryStore.SortOrder.INSERTION.ordinal(). This command only reads data.
EXPORT_ALL = Struct(">iiii").pack(12, 8, 4, 0)


class GeometryError(Exception):
    """The Java service rejected the request or returned an invalid snapshot."""


def decode_snapshot(payload, offset, limit):
    """Walk the three lists, allocating cards only for the requested window."""
    data = memoryview(payload)
    cursor = 0
    total = 0
    objects = []

    def take(size):
        nonlocal cursor
        if size < 0 or size > len(data) - cursor:
            raise GeometryError("Invalid record size")
        cursor += size
        return data[cursor - size:cursor]

    def count():
        size, = INTEGER.unpack(take(INTEGER.size))
        if size < 0:
            raise GeometryError("Negative list length")
        return size

    for kind, record in (("point", POINT_ENTRY), ("circle", CIRCLE_ENTRY)):
        size = count()
        segment = take(size * record.size)
        first = max(0, offset - total)
        last = min(size, offset + limit - total)
        for i in range(first, last):
            key, x, y, *radius = record.unpack_from(segment, i * record.size)
            if not all(map(math.isfinite, (x, y, *radius))) or (radius and radius[0] < 0):
                raise GeometryError("Invalid geometry")
            obj = {"type": kind, "id": key, "x": x, "y": y}
            if radius:
                obj["radius"] = radius[0]
            objects.append(obj)
        total += size

    paths = count()
    for i in range(paths):
        key, producer, size = PATH_HEADER.unpack(take(PATH_HEADER.size))
        if size < 1:
            raise GeometryError("Empty path")
        segment = take(size * POINT.size)
        if not offset <= total + i < offset + limit:
            continue
        # Always include both endpoints. Avoid millions of Python tuples for long paths.
        visible = min(size, PREVIEW_POINTS)
        points = []
        for j in range(visible):
            index = j * (size - 1) // max(visible - 1, 1)
            x, y = POINT.unpack_from(segment, index * POINT.size)
            if not math.isfinite(x) or not math.isfinite(y):
                raise GeometryError("Invalid path coordinate")
            points.append((x, y))
        objects.append({"type": "path", "id": key, "producerId": producer,
                        "points": points, "pointCount": size})
    if cursor != len(data):
        raise GeometryError("Unexpected trailing bytes")
    return objects, total + paths


async def read_geometry(host, port, offset, limit):
    """Request one snapshot. The PZ8 server ends the session on EOF."""
    async with asyncio.timeout(10):
        reader, writer = await asyncio.open_connection(host, port)
        try:
            writer.write(EXPORT_ALL)
            await writer.drain()
            status, length = HEADER.unpack(await reader.readexactly(HEADER.size))
            if status != 0 or not 0 <= length <= MAX_PAYLOAD:
                raise GeometryError("Invalid response header")
            payload = await reader.readexactly(length)
        finally:
            writer.close()
            await writer.wait_closed()
    return await asyncio.to_thread(decode_snapshot, payload, offset, limit)
