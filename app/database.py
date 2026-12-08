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
    """Init database, create all models as tables and add missing columns
    """
    if not os.path.exists(DB_PATH):
        os.mkdir(DB_PATH)

    async with ENGINE.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        await connection.run_sync(add_missing_columns)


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
