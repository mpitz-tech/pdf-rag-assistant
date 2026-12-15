"""Turn a PDF into clean per-page text.

Considerations (see README, "Text extraction"):
- Keep text per page, so every chunk and citation maps to exactly one page.
- Remove boilerplate that repeats on most pages (headers, footers, legal lines, hidden
  template text). Lines are compared with digits masked, so "Page 2/18" and "Page 3/18"
  count as the same line.
- Re-join words hyphenated across line breaks ("infor-\\nmation" -> "information").
- Flag pages with almost no text layer (scans, charts saved as images) for OCR.
"""

import io
import logging
import re
from collections import Counter
from dataclasses import dataclass
from typing import List

from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)

OCR_MAX_WORDS = 25        # pages with fewer words than this are OCR candidates...
OCR_ALWAYS_BELOW = 5      # ...always when nearly empty, otherwise only if the page holds an image
BOILERPLATE_SHARE = 0.5   # a line on at least half the pages is boilerplate
BOILERPLATE_MIN_PAGES = 3


@dataclass
class Page:
    number: int            # 1-based, as a reader would cite it
    text: str
    needs_ocr: bool = False


def _mask_digits(line: str) -> str:
    return re.sub(r"\d+", "#", line.strip().lower())


def _page_has_image(page) -> bool:
    try:
        return len(page.images) > 0
    except Exception:  # some PDFs have malformed image objects; treat as no image
        return False


def _clean(text: str) -> str:
    text = text.replace("​", "").replace("­", "")
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)            # de-hyphenate line breaks
    text = re.sub(r"(?:\.[ \t]?){4,}", " ", text)           # dot leaders in tables of contents
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def remove_boilerplate(page_texts: List[str]) -> List[str]:
    """Drop lines that repeat (digits masked) on at least half the pages."""
    line_counts = Counter()
    for text in page_texts:
        line_counts.update({_mask_digits(l) for l in text.split("\n") if l.strip()})
    threshold = max(BOILERPLATE_MIN_PAGES, BOILERPLATE_SHARE * len(page_texts))
    boilerplate = {line for line, n in line_counts.items() if n >= threshold}
    return ["\n".join(l for l in text.split("\n") if _mask_digits(l) not in boilerplate)
            for text in page_texts]


def extract_pages(pdf_bytes: bytes) -> List[Page]:
    """Extract cleaned text for every page and flag pages that need OCR."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    texts, page_objs = [], []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            texts.append("")
        page_objs.append(page)

    pages = []
    for number, (text, page) in enumerate(zip(remove_boilerplate(texts), page_objs), start=1):
        clean = _clean(text)
        words = len(clean.split())
        needs_ocr = words < OCR_ALWAYS_BELOW or (words < OCR_MAX_WORDS and _page_has_image(page))
        pages.append(Page(number=number, text=clean, needs_ocr=needs_ocr))
    return pages
