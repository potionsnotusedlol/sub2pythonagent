"""PostgreSQL connection and task table initialization."""
import os
from functools import lru_cache

from sqlalchemy import URL, inspect, text
from sqlalchemy.schema import CreateColumn
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from models import Base


@lru_cache(maxsize=1)
def get_engine():
    """Create the engine only when the configured database is actually used."""
    url = URL.create(
        "postgresql+asyncpg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ.get("POSTGRES_HOST", "db"),
        database=os.environ["POSTGRES_DB"],
    )
    return create_async_engine(url, pool_pre_ping=True)


def upgrade_todos(connection):
    table = Base.metadata.tables["todos"]
    names = {col["name"] for col in inspect(connection).get_columns(table.name)}
    if "task" in names and "title" not in names:
        connection.execute(text("ALTER TABLE todos RENAME COLUMN task TO title"))
        names.add("title")

    if "source" in table.c and "source" not in names:
        connection.execute(text(
            "ALTER TABLE todos ADD COLUMN source VARCHAR(9) NOT NULL DEFAULT 'created'"
        ))
        names.add("source")
    for column in table.columns:
        if column.name in names:
            continue
        if not column.nullable:
            raise RuntimeError(f"Explicit migration required for todos.{column.name}")
        definition = CreateColumn(column).compile(dialect=connection.dialect)
        connection.exec_driver_sql(f"ALTER TABLE todos ADD COLUMN {definition}")


async def init_db():
    async with get_engine().begin() as connection:
        # Serialize schema checks across simultaneous application starts.
        await connection.execute(text("SELECT pg_advisory_xact_lock(hashtext('todo.init_db'))"))
        await connection.run_sync(Base.metadata.create_all)
        await connection.run_sync(upgrade_todos)


async def get_db():
    sessions = async_sessionmaker(get_engine(), autoflush=False, expire_on_commit=False)
    async with sessions() as database:
        yield database
