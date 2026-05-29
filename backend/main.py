from services.ocr_service import (
    extract_text_from_image
)

from services.rag_service import (
    store_meeting_context,
    search_similar_meetings
)

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from pydantic import BaseModel
from sqlalchemy.orm import Session

import shutil

from agents.summarizer_agent import summarize_meeting
from agents.task_agent import extract_tasks
from agents.email_agent import generate_followup_email
from agents.reminder_agent import generate_reminders

from services.whisper_service import transcribe_audio

from database.db import SessionLocal
from services.task_service import save_tasks
from database.models import Task

app = FastAPI()

class TranscriptRequest(BaseModel):
    transcript: str
    tone: str = "professional"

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

    store_meeting_context(
    request.transcript
   )

    email = generate_followup_email(
        summary=summary,
        tasks=tasks,
        tone=request.tone
    )

    reminders = generate_reminders(
        tasks=tasks
    )

    return {
        "summary": summary,
        "tasks": tasks,
        "email": email,
        "reminders": reminders,
        "transcript": request.transcript
    }

@app.post("/analyze-audio")

async def analyze_audio(
    audio: UploadFile = File(...),
    tone: str = Form("professional"),
    db: Session = Depends(get_db)
):

    file_path = f"../uploads/{audio.filename}"

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(
            audio.file,
            buffer
        )

    try:
        transcript = transcribe_audio(
            file_path
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Audio transcription failed: {exc}"
        )

    summary = summarize_meeting(
        transcript
    )

    tasks = extract_tasks(
        transcript
    )

    save_tasks(db, tasks)

    store_meeting_context(
    transcript
    )

    email = generate_followup_email(
        summary=summary,
        tasks=tasks,
        tone=tone
    )

    reminders = generate_reminders(
        tasks=tasks
    )

    return {
        "transcript": transcript,
        "summary": summary,
        "tasks": tasks,
        "email": email,
        "reminders": reminders
    }

@app.post("/analyze-image")

async def analyze_image(
    image: UploadFile = File(...),
    tone: str = Form("professional"),
    db: Session = Depends(get_db)
):

    file_path = f"../uploads/{image.filename}"

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(
            image.file,
            buffer
        )

    extracted_text = extract_text_from_image(
        file_path
    )

    summary = summarize_meeting(
        extracted_text
    )

    tasks = extract_tasks(
        extracted_text
    )

    save_tasks(db, tasks)

    store_meeting_context(
    extracted_text
    )

    email = generate_followup_email(
        summary=summary,
        tasks=tasks,
        tone=tone
    )

    reminders = generate_reminders(
        tasks=tasks
    )

    return {
        "extracted_text": extracted_text,
        "summary": summary,
        "tasks": tasks,
        "email": email,
        "reminders": reminders
    }

@app.get("/search-meetings")

def search_meetings(
    query: str
):

    results = search_similar_meetings(
        query
    )

    return {
        "results": results
    }

@app.get("/tasks")

def get_tasks(
    db: Session = Depends(get_db)
):

    tasks = db.query(Task).all()

    return tasks