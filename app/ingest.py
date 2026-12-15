"""Ingestion: PDF bytes -> pages -> (OCR where needed) -> chunks -> embeddings -> store."""

import hashlib
from pathlib import Path

from app.chunking import chunk_document
from app.mistral_client import MistralClient, MistralError
from app.pdf_extract import extract_pages
from app.store import Store


def embedding_text(doc_name: str, text: str) -> str:
    """Prefix the document title so a chunk keeps its context ("NIST ... : govern the risk")."""
    return f"{Path(doc_name).stem}\n{text}"


def ingest_pdf(name: str, data: bytes, store: Store, client: MistralClient) -> dict:
    """Ingest one PDF and return a status record for the API response."""
    if not data.startswith(b"%PDF"):
        return {"name": name, "status": "rejected", "reason": "not a PDF file"}

    doc_id = hashlib.sha256(data).hexdigest()[:12]
    if store.has_document(doc_id):
        return {"name": name, "status": "skipped", "reason": "already ingested (same file contents)",
                "doc_id": doc_id}

    try:
        pages = extract_pages(data)
    except Exception as exc:
        return {"name": name, "status": "rejected", "reason": f"could not read PDF: {exc}"}

    ocr_pages = [p.number for p in pages if p.needs_ocr]
    ocr_note = None
    if ocr_pages:
        try:
            ocr_text = client.ocr_pages(data, ocr_pages)
            for page in pages:
                if page.number in ocr_text and len(ocr_text[page.number].split()) > len(page.text.split()):
                    page.text = ocr_text[page.number]
        except MistralError as exc:
            ocr_note = f"OCR failed, image-only pages skipped: {exc}"

    chunks = chunk_document(doc_id, name, pages)
    if not chunks:
        return {"name": name, "status": "rejected", "doc_id": doc_id,
                "reason": "no extractable text, even after OCR"}

    vectors = client.embed([embedding_text(name, c.text) for c in chunks])
    info = {"name": name, "pages": len(pages), "chunks": len(chunks), "ocr_pages": ocr_pages}
    store.add_document(doc_id, info, chunks, vectors)
    result = {"name": name, "status": "ingested", "doc_id": doc_id, **info}
    if ocr_note:
        result["note"] = ocr_note
    return result
