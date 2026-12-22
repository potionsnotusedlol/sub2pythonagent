"""Todo models
"""
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import Enum as SqlEnum, Column, Integer, Boolean, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def utc_now():
    """Current UTC time as a naive datetime, which SQLite stores as UTC
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Tags(str, Enum):
    study = "учёба"
    personal = "личное"
    plans = "планы"


class Source(str, Enum):
    created = "created"
    generated = "generated"
    exported = "exported"


class Todo(Base):
    """Todo model
    """
    __tablename__ = 'todos'
    id = Column(Integer, primary_key=True)
    title = Column(Text)
    source = Column(SqlEnum(Source, native_enum=False), default=Source.created, server_default="created", nullable=False)
    details = Column(Text)
    completed = Column(Boolean, default=False)
    tag = Column(Text, default=Tags.plans)
    created_at = Column(DateTime, nullable=True, default=utc_now)
    completed_at = Column(DateTime, nullable=True)
    author_id = Column(Text, nullable=True)

    def __repr__(self):
        return f'<Todo {self.id}>'
