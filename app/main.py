"""FastAPI entry point: one endpoint to ingest PDFs, one to ask questions."""

from functools import lru_cache
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.ingest import ingest_pdf
from app.pipeline import answer_question
from app.mistral_client import MistralClient
from app.store import Store

app = FastAPI(title="PDF RAG Assistant")
STATIC = Path(__file__).parent / "static"


@lru_cache
def get_store() -> Store:
    return Store()


@lru_cache
def get_client() -> MistralClient:
    return MistralClient()


class Turn(BaseModel):
    role: str      # "user" or "assistant"
    content: str


class QueryRequest(BaseModel):
    question: str
    history: List[Turn] = []


@app.post("/ingest")
async def ingest(files: List[UploadFile] = File(...)):
    """Accept one or more PDF files and add them to the knowledge base."""
    results = []
    for upload in files:
        data = await upload.read()
        results.append(ingest_pdf(upload.filename or "upload.pdf", data, get_store(), get_client()))
    return {"files": results}


@app.get("/documents")
def documents():
    """List ingested documents (used by the UI sidebar)."""
    store = get_store()
    return {"documents": [{"doc_id": d, **info} for d, info in store.documents.items()],
            "total_chunks": len(store.chunks)}


@app.post("/query")
def query(req: QueryRequest):
    """Answer a question from the ingested PDFs, with citations and a trace of every step."""
    history = [t.model_dump() for t in req.history]
    return answer_question(req.question, history, get_store(), get_client())


@app.get("/", include_in_schema=False)
def ui():
    """The chat page. It uses the same /ingest, /query and /documents endpoints as any other client."""
    return FileResponse(STATIC / "index.html")
