"""Split page text into overlapping chunks that never cross a page break.

Considerations (see README, "Chunking"):
- ~300 words per chunk: small enough that a match is specific, large enough to keep the
  surrounding context an answer needs.
- Chunks end on sentence boundaries; ~50 words of overlap so an idea split between two
  chunks still appears whole in one of them.
- Chunks stay inside one page, so a citation always points to exactly one page.
- Short pages (slides, title pages) stay whole as a single chunk.
- Text with no sentence punctuation (tables) is cut by word count instead.
"""

import re
from dataclasses import dataclass
from typing import List

from app import config
from app.pdf_extract import Page

_SENTENCE_END = re.compile(r"(?<=[.!?;:])\s+|\n\s*\n")


@dataclass
class Chunk:
    id: str           # "<doc_id>:<page>:<n>"
    doc_id: str
    doc_name: str
    page: int         # 1-based page; 0 for the generated document overview
    text: str
    kind: str = "text"   # "text" (from the PDF) or "overview" (generated at ingestion)


def split_sentences(text: str) -> List[str]:
    """Split on sentence punctuation and blank lines; cut over-long runs (tables) by words."""
    pieces = []
    for part in _SENTENCE_END.split(text):
        words = part.split()
        if not words:
            continue
        for i in range(0, len(words), config.CHUNK_WORDS):
            pieces.append(" ".join(words[i:i + config.CHUNK_WORDS]))
    return pieces


def chunk_page(text: str,
               target: int = config.CHUNK_WORDS,
               overlap: int = config.CHUNK_OVERLAP_WORDS,
               min_words: int = config.MIN_CHUNK_WORDS,
               short_page: int = config.SLIDE_MAX_WORDS) -> List[str]:
    """Pack sentences into ~target-word chunks with ~overlap words carried forward."""
    if len(text.split()) <= short_page:
        return [" ".join(text.split())] if text.strip() else []

    sentences = split_sentences(text)
    chunks, current = [], []
    for sentence in sentences:
        current_len = sum(len(s.split()) for s in current)
        if current and current_len + len(sentence.split()) > target:
            chunks.append(current)
            # Carry the last sentences (up to `overlap` words) into the next chunk.
            carried, carried_len = [], 0
            for s in reversed(current):
                if carried_len + len(s.split()) > overlap:
                    break
                carried.insert(0, s)
                carried_len += len(s.split())
            current = carried
        current.append(sentence)
    if current:
        new_words = sum(len(s.split()) for s in current)
        if chunks and new_words < min_words:
            chunks[-1].extend(s for s in current if s not in chunks[-1])
        else:
            chunks.append(current)
    return [" ".join(c) for c in chunks]


def chunk_document(doc_id: str, doc_name: str, pages: List[Page]) -> List[Chunk]:
    chunks = []
    for page in pages:
        if len(page.text.split()) < config.MIN_PAGE_WORDS:
            continue  # near-empty pages ("Table of Contents", blank backs) only add noise
        for n, text in enumerate(chunk_page(page.text)):
            chunks.append(Chunk(id=f"{doc_id}:{page.number}:{n}", doc_id=doc_id,
                                doc_name=doc_name, page=page.number, text=text))
    return chunks
