"""FastAPI entry point: one endpoint to ingest PDFs, one to ask questions."""

from typing import List

from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel

app = FastAPI(title="PDF RAG Assistant")


class Turn(BaseModel):
    role: str      # "user" or "assistant"
    content: str


class QueryRequest(BaseModel):
    question: str
    history: List[Turn] = []


@app.post("/ingest")
async def ingest(files: List[UploadFile] = File(...)):
    """Accept one or more PDF files and add them to the knowledge base."""
    return {"files": [{"name": f.filename, "status": "not implemented yet"} for f in files]}


@app.post("/query")
async def query(req: QueryRequest):
    """Answer a question from the ingested PDFs."""
    return {"answer": "not implemented yet", "question": req.question}
