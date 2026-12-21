"""Database for todo
"""
import os

from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from models import Base

DB_PATH = "../data"
DB_URL = f"sqlite+aiosqlite:///{DB_PATH}/db.sqlite"

ENGINE = create_async_engine(DB_URL)
SESSIONLOCAL = async_sessionmaker(bind=ENGINE, autoflush=False, expire_on_commit=False)

async def init_db():
    """Init database, create all models as tables, rename task to title and add missing columns
    """
    if not os.path.exists(DB_PATH):
        os.mkdir(DB_PATH)

    async with ENGINE.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        await connection.run_sync(rename_task_column)
        await connection.run_sync(add_source)
        await connection.run_sync(add_missing_columns)


def rename_task_column(connection):
    """Rename the todos column task to title, for a database created before the rename
    """
    existing = {column["name"] for column in inspect(connection).get_columns("todos")}
    if "task" in existing and "title" not in existing:
        connection.execute(text("ALTER TABLE todos RENAME COLUMN task TO title"))


def add_source(connection):
    if not inspect(connection).has_table("todos"):
        return
    if "source" not in {col["name"] for col in inspect(connection).get_columns("todos")}:
        connection.execute(text("ALTER TABLE todos ADD COLUMN source VARCHAR(9) NOT NULL DEFAULT 'created'"))


def add_missing_columns(connection):
    """Add model columns that an existing todos table does not have yet
    """
    existing = {column["name"] for column in inspect(connection).get_columns("todos")}
    for column in Base.metadata.tables["todos"].columns:
        if column.name not in existing:
            column_type = column.type.compile(dialect=connection.dialect)
            connection.execute(text(f"ALTER TABLE todos ADD COLUMN {column.name} {column_type}"))


async def get_db():
    """Create session for each request
    """
    async with SESSIONLOCAL() as database:
        yield database
