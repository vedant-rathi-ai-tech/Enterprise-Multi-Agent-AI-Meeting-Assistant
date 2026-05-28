from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from agents.summarizer_agent import summarize_meeting
from agents.task_agent import extract_tasks

from database.db import SessionLocal
from services.task_service import save_tasks
from database.models import Task

app = FastAPI()

class TranscriptRequest(BaseModel):
    transcript: str

def get_db():

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():

    return {
        "message": "AI Meeting Assistant Backend Running"
    }

@app.post("/analyze")

def analyze_meeting(
    request: TranscriptRequest,
    db: Session = Depends(get_db)
):

    summary = summarize_meeting(
        request.transcript
    )

    tasks = extract_tasks(
        request.transcript
    )

    save_tasks(db, tasks)

    return {
        "summary": summary,
        "tasks": tasks
    }

@app.get("/tasks")

def get_tasks(
    db: Session = Depends(get_db)
):

    tasks = db.query(Task).all()

    return tasks