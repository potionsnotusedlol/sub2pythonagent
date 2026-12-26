"""Todo models
"""
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import Column, Integer, Boolean, Text, DateTime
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


class Todo(Base):
    """Todo model
    """
    __tablename__ = 'todos'
    id = Column(Integer, primary_key=True)
    title = Column(Text)
    details = Column(Text)
    image_path = Column(Text, nullable=True)
    image_hash = Column(Text, nullable=True, index=True)
    completed = Column(Boolean, default=False)
    tag = Column(Text, default=Tags.plans)
    created_at = Column(DateTime, nullable=True, default=utc_now)
    completed_at = Column(DateTime, nullable=True)
    author_id = Column(Text, nullable=True)

    def __repr__(self):
        return f'<Todo {self.id}>'
