from fastapi import FastAPI
from pydantic import BaseModel

from agents.summarizer_agent import summarize_meeting

app = FastAPI()

class TranscriptRequest(BaseModel):
    transcript: str

@app.get("/")
def home():
    return {
        "message": "AI Meeting Assistant Backend Running"
    }

@app.post("/summarize")
def summarize(request: TranscriptRequest):

    summary = summarize_meeting(
        request.transcript
    )

    return {
        "summary": summary
    }