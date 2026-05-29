import uuid

from vectorstore.chroma_client import (
    collection,
    embedding_model
)

def store_meeting_context(
    transcript: str
):

    embedding = embedding_model.encode(
        transcript
    ).tolist()

    collection.add(
        documents=[transcript],
        embeddings=[embedding],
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