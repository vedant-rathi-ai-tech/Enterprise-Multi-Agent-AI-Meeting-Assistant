from services.ocr_service import (
    extract_text_from_image
)

from services.rag_service import (
    store_meeting_context,
    search_similar_meetings,
    is_duplicate_meeting,
    record_processed_meeting
)

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)
from graph.agent_graph import graph

from pydantic import BaseModel
from sqlalchemy.orm import Session

import shutil

from agents.summarizer_agent import summarize_meeting
from services.task_extractor_service import extract_tasks
from tools.tool_functions import generate_followup_email
from agents.reminder_agent import generate_reminders

from services.whisper_service import transcribe_audio

from database.db import SessionLocal,Base,engine
from services.task_service import save_tasks
from database.models import Task

Base.metadata.create_all(bind=engine)

app = FastAPI()

class TranscriptRequest(BaseModel):
    transcript: str
    tone: str = "professional"

class AgentQuery(BaseModel):
    query: str
    chat_history: list = []
    confirm_action: bool | None = None

class TranscriptOnlyRequest(BaseModel):
    transcript: str

class EmailRequest(BaseModel):
    summary: str
    tone: str = "professional"

class ReminderRequest(BaseModel):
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

    transcript = request.transcript
    tasks = extract_tasks(transcript)
    duplicate = is_duplicate_meeting(transcript)

    if not duplicate:
        save_tasks(db, tasks)
        store_meeting_context(
            transcript=transcript,
            source="text"
        )
        record_processed_meeting(
            transcript=transcript,
            source="text"
        )
        message = "Meeting processed successfully"
    else:
        message = "Meeting already processed; not saved again"

    return {
        "message": message,
        "transcript": transcript,
        "tasks": tasks,
        "duplicate": duplicate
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

    tasks = extract_tasks(transcript)
    duplicate = is_duplicate_meeting(transcript)

    if not duplicate:
        save_tasks(db, tasks)
        store_meeting_context(
            transcript=transcript,
            source="audio"
        )
        record_processed_meeting(
            transcript=transcript,
            source="audio"
        )
        message = "Audio processed successfully"
    else:
        message = "Audio already processed; not saved again"

    return {
        "message": message,
        "transcript": transcript,
        "tasks": tasks,
        "duplicate": duplicate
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

    tasks = extract_tasks(extracted_text)
    duplicate = is_duplicate_meeting(extracted_text)

    if not duplicate:
        save_tasks(db, tasks)
        store_meeting_context(
            transcript=extracted_text,
            source="image"
        )
        record_processed_meeting(
            transcript=extracted_text,
            source="image"
        )
        message = "Image processed successfully"
    else:
        message = "Image already processed; not saved again"

    return {
        "message": message,
        "extracted_text": extracted_text,
        "tasks": tasks,
        "duplicate": duplicate
   }

@app.post("/generate-summary")
def generate_summary(
    request: TranscriptOnlyRequest
):

    summary = summarize_meeting(
        request.transcript
    )

    return {
        "summary": summary
    }

@app.post("/generate-email")
def generate_email(
    request: EmailRequest
):

    email = generate_followup_email(
        summary=request.summary,
        tasks=[],
        tone=request.tone
    )

    return {
        "email": email
    }

@app.post("/generate-reminders")
def generate_reminders_endpoint(
    request: ReminderRequest
):

    tasks = extract_tasks(
        request.transcript
    )

    reminders = generate_reminders(
        tasks
    )

    return {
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

@app.post("/agent")

def agent_chat(
    request: AgentQuery
):

    result = graph.invoke(
        {
            "query": request.query,
            "chat_history": request.chat_history,
            "confirm_action": None,
            "selected_agent": "",
            "selected_tool": "",
            "tool_parameters": {},
            "result": "",
            "final_answer": "",
        }
    )

    return result

@app.get("/tasks")

def get_tasks(
    db: Session = Depends(get_db)
):

    tasks = db.query(Task).all()

    return tasks