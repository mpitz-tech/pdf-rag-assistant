"""Ingest every PDF in a folder without starting the server (same code path as POST /ingest).

Usage:  python scripts/ingest_folder.py data/docs
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ingest import ingest_pdf            # noqa: E402
from app.mistral_client import MistralClient  # noqa: E402
from app.store import Store                   # noqa: E402


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data/docs")
    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDF files in {folder}")
    store, client = Store(), MistralClient()
    start = time.time()
    for path in pdfs:
        r = ingest_pdf(path.name, path.read_bytes(), store, client)
        detail = (f"{r['pages']} pages, {r['chunks']} passages"
                  + (f", OCR on {len(r['ocr_pages'])} pages" if r.get("ocr_pages") else "")
                  if r["status"] == "ingested" else r.get("reason", ""))
        print(f"{r['status']:9} {path.name}  ({detail})")
    print(f"\n{len(store.documents)} documents, {len(store.chunks)} passages in the index ({time.time() - start:.0f}s)")


if __name__ == "__main__":
    main()
