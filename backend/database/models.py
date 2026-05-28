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