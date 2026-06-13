from sqlalchemy import Column, Integer, String

from database.db import Base

class Task(Base):

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    task = Column(String)

    owner = Column(String)

    deadline = Column(String)

    priority = Column(String)

    status = Column(String, default="Pending")


class ProcessedMeeting(Base):

    __tablename__ = "processed_meetings"

    id = Column(Integer, primary_key=True, index=True)

    text_hash = Column(String, unique=True, index=True)

    source = Column(String)

    transcript = Column(String)