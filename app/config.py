"""Central settings. Every tunable number lives here so the README can point to one place."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_BASE_URL = "https://api.mistral.ai/v1"

# Models: a small, fast model for the helper steps; the strongest available model writes the answer.
EMBED_MODEL = "mistral-embed"
FAST_MODEL = "mistral-small-latest"      # intent + rewrite, re-ranking
ANSWER_MODEL = "mistral-medium-latest"   # final answer
# The hallucination filter uses the stronger model: in testing the small model removed true sentences
# (and honest "the documents don't say" statements); the medium model did not, at the same latency.
EVIDENCE_MODEL = os.getenv("EVIDENCE_MODEL", ANSWER_MODEL)
OCR_MODEL = "mistral-ocr-latest"         # pages with no text layer

# Storage (plain files, no vector database)
INDEX_DIR = ROOT / "data" / "index"

# Chunking
CHUNK_WORDS = 300          # target words per chunk
CHUNK_OVERLAP_WORDS = 50   # words repeated between neighbouring chunks
MIN_CHUNK_WORDS = 20       # shorter leftovers are merged into the previous chunk on the same page
SLIDE_MAX_WORDS = 120      # pages this short are treated as one chunk (slides, title pages)
MIN_PAGE_WORDS = 8         # pages with less text than this are skipped (after OCR)

# Retrieval
CANDIDATES_PER_SEARCH = 30  # how many results each search contributes before fusion
RRF_K = 60                  # standard reciprocal rank fusion constant
RERANK_CANDIDATES = 15      # fused results sent to the re-ranker
TOP_K = 5                   # passages given to the answer model

# Evidence gates ("insufficient evidence" if either fails). Set from the evaluation (eval/RESULTS.md):
# similarity alone could not separate answerable from unanswerable questions, so it is a loose floor
# and the re-ranker relevance is the main gate.
# Overridable from the environment so the evaluation can sweep them.
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", "0.60"))   # best cosine similarity among the top passages
MIN_RERANK_SCORE = float(os.getenv("MIN_RERANK_SCORE", "7"))  # best re-ranker relevance (0-10)

# Request limits
MAX_QUESTION_CHARS = 2000
MAX_HISTORY_CHARS = 20000
MAX_UPLOAD_BYTES = 50_000_000   # per file

# Conversation memory used to rewrite follow-up questions
HISTORY_TURNS = 3

# Evidence check: what to do with answer sentences the passages don't support.
# "remove" (strict: drop them and say so) or "flag" (keep them, marked as unsupported).
EVIDENCE_ACTION = "remove"
