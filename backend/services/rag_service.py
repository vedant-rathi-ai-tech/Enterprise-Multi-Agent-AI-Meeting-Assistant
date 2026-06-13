import hashlib
import uuid
from datetime import date

from vectorstore.chroma_client import (
    collection,
    embedding_model
)
from database.db import SessionLocal
from database.models import ProcessedMeeting


def normalize_transcript(transcript: str) -> str:
    return " ".join(transcript.strip().lower().split())


def compute_transcript_hash(transcript: str) -> str:
    normalized = normalize_transcript(transcript)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def is_duplicate_meeting(transcript: str) -> bool:
    text_hash = compute_transcript_hash(transcript)
    db = SessionLocal()
    try:
        existing = (
            db.query(ProcessedMeeting)
            .filter(ProcessedMeeting.text_hash == text_hash)
            .first()
        )
        return existing is not None
    finally:
        db.close()


def record_processed_meeting(transcript: str, source: str = "unknown") -> None:
    text_hash = compute_transcript_hash(transcript)
    db = SessionLocal()
    try:
        existing = (
            db.query(ProcessedMeeting)
            .filter(ProcessedMeeting.text_hash == text_hash)
            .first()
        )
        if existing:
            return

        processed_meeting = ProcessedMeeting(
            text_hash=text_hash,
            source=source,
            transcript=transcript
        )
        db.add(processed_meeting)
        db.commit()
    finally:
        db.close()


def store_meeting_context(
    transcript: str,
    source: str = "text"
):

    embedding = embedding_model.encode(
        transcript
    ).tolist()

    collection.add(
        documents=[transcript],

        embeddings=[embedding],

        metadatas=[
            {
                "source": source,
                "date": str(date.today())
            }
        ],

        ids=[str(uuid.uuid4())]
    )

def search_similar_meetings(
    query: str,
    top_k: int = 3
):

    query_embedding = embedding_model.encode(
        query
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    return results["documents"][0]


def get_total_meetings() -> int:
    return collection.count()

def search_similar_meetings_for_chat(
    query: str
):

    query_embedding = embedding_model.encode(
        query
    ).tolist()

    total_meetings = collection.count()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=total_meetings
    )

    return results["documents"][0]