"""Retrieval, built from scratch: BM25 keyword search, cosine semantic search, and
reciprocal rank fusion (RRF) to combine them.

Why combine? Keyword search is precise on exact terms (tickers, figures, section names like
"GOVERN 1.2"); semantic search handles paraphrase ("pay off debt" ~ "repay borrowings").
Their raw scores are on incomparable scales (BM25 is unbounded, cosine is 0-1), so RRF merges
by *rank* instead: score = sum over lists of 1 / (k + rank). It needs no tuning or score
normalization, and a passage ranked well by both searches rises to the top.
"""

import math
import re
from collections import Counter
from typing import Dict, List, Sequence, Tuple

import numpy as np

from app import config

Ranked = List[Tuple[int, float]]   # (chunk index, score), best first

_TOKEN = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*")
STOPWORDS = set("""a an and are as at be but by for from has have how i in is it its of on or
that the their there these this to was were what when where which who why will with does did
do can about into than then them they we you your our""".split())


# Identifiers such as "IR-4", "W-4", "10-Q" or "AC-2": letters and digits joined by hyphens, with a digit.
_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)+")


def tokenize(text: str) -> List[str]:
    """Lowercase word and number tokens; keeps figures like 11.6 or 46,25 intact.

    Hyphenated identifiers are also kept whole ("ir-4" as well as "ir" and "4"). Split apart, the
    "4" matches nearly every page; whole, the identifier is a rare and precise search term.
    """
    text = text.lower()
    tokens = [t for t in _TOKEN.findall(text) if t not in STOPWORDS]
    tokens += [m for m in _IDENTIFIER.findall(text) if any(ch.isdigit() for ch in m)]
    return tokens


class BM25:
    """Okapi BM25 over a fixed list of documents (here: chunks)."""

    def __init__(self, documents: Sequence[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.doc_tokens = [Counter(tokenize(d)) for d in documents]
        self.doc_len = [sum(c.values()) for c in self.doc_tokens]
        self.avg_len = (sum(self.doc_len) / len(self.doc_len)) if self.doc_len else 0.0
        df = Counter()
        for counts in self.doc_tokens:
            df.update(counts.keys())
        n = len(documents)
        # Standard BM25 idf with +1 so very common terms never go negative.
        self.idf: Dict[str, float] = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> np.ndarray:
        out = np.zeros(len(self.doc_tokens), dtype=np.float32)
        terms = set(tokenize(query))
        for i, counts in enumerate(self.doc_tokens):
            norm = self.k1 * (1 - self.b + self.b * self.doc_len[i] / (self.avg_len or 1))
            s = 0.0
            for t in terms:
                tf = counts.get(t)
                if tf:
                    s += self.idf[t] * tf * (self.k1 + 1) / (tf + norm)
            out[i] = s
        return out

    def search(self, query: str, top_n: int) -> Ranked:
        return top_ranked(self.scores(query), top_n)


def top_ranked(scores: np.ndarray, top_n: int) -> Ranked:
    """Indices of the top_n positive scores, best first."""
    if scores.size == 0:
        return []
    order = np.argsort(-scores)[:top_n]
    return [(int(i), float(scores[i])) for i in order if scores[i] > 0]


def rrf_fuse(rankings: List[Ranked], k: int = config.RRF_K) -> Ranked:
    """Reciprocal rank fusion: each list adds 1 / (k + rank) for every item it ranks."""
    fused: Dict[int, float] = {}
    for ranking in rankings:
        for rank, (idx, _score) in enumerate(ranking, start=1):
            fused[idx] = fused.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(fused.items(), key=lambda item: item[1], reverse=True)
