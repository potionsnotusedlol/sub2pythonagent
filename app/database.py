"""Database for todo
"""
import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session  #pylint: disable=unused-import
from sqlalchemy.exc import OperationalError

from models import Base

DB_PATH = "../data"
DB_URL = f"sqlite:///{DB_PATH}/db.sqlite"

ENGINE = create_engine(DB_URL, connect_args={"check_same_thread": False})
# for logging all SQL-queries
#ENGINE = create_engine(DB_URL, connect_args={"check_same_thread": False}, echo=True)
SESSIONLOCAL = sessionmaker(autocommit=False, autoflush=False, bind=ENGINE)

def init_db():
    """Init database, create all models as tables
    """
    if not os.path.exists(DB_PATH):
        os.mkdir(DB_PATH)

    # check_same_thread is for SQLite only
    Base.metadata.create_all(bind=ENGINE)
    add_missing_columns()


def add_missing_columns():
    """Add model columns that an existing todos table does not have yet
    """
    existing = {column["name"] for column in inspect(ENGINE).get_columns("todos")}
    with ENGINE.begin() as connection:
        for column in Base.metadata.tables["todos"].columns:
            if column.name not in existing:
                column_type = column.type.compile(dialect=ENGINE.dialect)
                connection.execute(text(f"ALTER TABLE todos ADD COLUMN {column.name} {column_type}"))


def get_db():
    """Create session/connection for each request
    """
    database = SESSIONLOCAL()
    try:
        yield database
    finally:
        database.close()
