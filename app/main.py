"""FastAPI entry point: ingest PDFs, ask questions, manage the library."""

import json
import queue
import threading
from functools import lru_cache
from pathlib import Path
from typing import List, Literal

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field, field_validator

from app import config
from app.ingest import ingest_pdf
from app.mistral_client import MistralClient, MistralError
from app.pipeline import answer_question
from app.store import Store

app = FastAPI(title="PDF RAG Assistant",
              description="Ask questions about a set of PDF files. Answers cite a file and page, "
                          "and the system says 'insufficient evidence' rather than guess.")
STATIC = Path(__file__).parent / "static"


@lru_cache
def get_store() -> Store:
    return Store()


@lru_cache
def get_client() -> MistralClient:
    return MistralClient()


@app.exception_handler(MistralError)
def mistral_error(request: Request, exc: MistralError):
    """A missing key, a rejected key or a Mistral outage becomes a readable 503, not a bare 500."""
    return JSONResponse(status_code=503, content={"error": "mistral_unavailable", "detail": _explain(exc)})


def _explain(exc: Exception) -> str:
    text = str(exc)
    if "(401)" in text:
        return "Mistral rejected the API key. Check MISTRAL_API_KEY in your .env file, then restart the server."
    if "(402)" in text:
        return "The Mistral account has no active plan or budget. Activate a plan at console.mistral.ai."
    if "(429)" in text:
        return "Mistral is rate-limiting this key. Wait a minute and try again."
    return text[:300]


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=config.MAX_HISTORY_CHARS)


class QueryRequest(BaseModel):
    question: str = Field(max_length=config.MAX_QUESTION_CHARS)
    history: List[Turn] = Field(default=[], max_length=20)

    @field_validator("question")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("question must not be empty")
        return value.strip()


@app.post("/ingest")
def ingest(files: List[UploadFile] = File(...)):
    """Accept one or more PDF files and add them to the knowledge base.

    Each file gets its own result: "ingested", "skipped" (same contents already ingested),
    "rejected" (with a reason) or "failed" (Mistral was unavailable). One bad file never fails the others.
    """
    results = []
    for upload in files:
        name = Path(upload.filename or "upload.pdf").name
        data = upload.file.read(config.MAX_UPLOAD_BYTES + 1)
        if len(data) > config.MAX_UPLOAD_BYTES:
            results.append({"name": name, "status": "rejected",
                            "reason": f"larger than {config.MAX_UPLOAD_BYTES // 1_000_000} MB"})
            continue
        try:
            results.append(ingest_pdf(name, data, get_store(), get_client()))
        except MistralError as exc:
            results.append({"name": name, "status": "failed", "reason": _explain(exc)})
    return {"files": results}


@app.get("/documents")
def documents():
    """List ingested documents."""
    store = get_store()
    return {"documents": [{"doc_id": d, **info} for d, info in store.documents.items()],
            "total_chunks": len(store.chunks)}


@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    """Remove a document and all of its passages from the knowledge base."""
    if not get_store().remove_document(doc_id):
        raise HTTPException(status_code=404, detail="No document with that id")
    return {"deleted": doc_id}


@app.post("/query")
def query(req: QueryRequest):
    """Answer a question from the ingested PDFs, with citations and a trace of every step."""
    history = [t.model_dump() for t in req.history]
    return answer_question(req.question, history, get_store(), get_client())


@app.post("/query/stream")
def query_stream(req: QueryRequest):
    """Same as /query, but reports each pipeline stage as it starts.

    Returns newline-delimited JSON: {"stage": "search"} ... then {"result": {...}} or {"error": "..."}.
    """
    history = [t.model_dump() for t in req.history]
    events: "queue.Queue[dict]" = queue.Queue()

    def work():
        try:
            result = answer_question(req.question, history, get_store(), get_client(),
                                     on_stage=lambda name: events.put({"stage": name}))
            events.put({"result": result})
        except MistralError as exc:
            events.put({"error": _explain(exc)})
        except Exception as exc:  # the stream has already started, so report instead of raising
            events.put({"error": f"Unexpected error: {exc}"})

    threading.Thread(target=work, daemon=True).start()

    def stream():
        while True:
            event = events.get()
            yield json.dumps(event) + "\n"
            if "result" in event or "error" in event:
                return

    return StreamingResponse(stream(), media_type="application/x-ndjson")


@app.get("/health")
def health():
    """Is the server configured? The UI uses this to warn about a missing API key before the first question."""
    return {"api_key_configured": bool(config.MISTRAL_API_KEY) and config.MISTRAL_API_KEY != "your-key-here",
            "documents": len(get_store().documents), "chunks": len(get_store().chunks)}


@app.get("/", include_in_schema=False)
def ui():
    """The chat page. It uses the same endpoints as any other client."""
    return FileResponse(STATIC / "index.html")
