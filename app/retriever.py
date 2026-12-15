"""Hybrid retrieval over the store. `mode` exists so the evaluation can compare strategies."""

from dataclasses import dataclass
from typing import List, Optional

from app import config
from app.ingest import embedding_text
from app.mistral_client import MistralClient
from app.search import BM25, rrf_fuse, top_ranked
from app.store import Store

MODES = ("keyword", "semantic", "hybrid")


@dataclass
class Candidate:
    index: int                  # position in store.chunks
    cosine: float               # semantic similarity to the query (always computed, used by the evidence gate)
    bm25: float
    fused: float                # rank-fusion score (or the single search's score in single modes)
    rerank: Optional[float] = None


class Retriever:
    def __init__(self, store: Store, client: MistralClient):
        self.store, self.client = store, client
        self._bm25: Optional[BM25] = None
        self._bm25_version = -1
        self._query_vectors: dict = {}   # identical queries are embedded once

    def _keyword_index(self) -> BM25:
        if self._bm25 is None or self._bm25_version != self.store.version:
            texts = [embedding_text(c.doc_name, c.text) for c in self.store.chunks]
            self._bm25, self._bm25_version = BM25(texts), self.store.version
            self._query_vectors.clear()
        return self._bm25

    def search(self, query: str, mode: str = "hybrid",
               top_n: int = config.RERANK_CANDIDATES) -> List[Candidate]:
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if not self.store.chunks:
            return []

        if query not in self._query_vectors:
            self._query_vectors[query] = self.client.embed([query])[0]
        cosine = self.store.cosine_scores(self._query_vectors[query])
        bm25 = self._keyword_index().scores(query)
        semantic_ranked = top_ranked(cosine, config.CANDIDATES_PER_SEARCH)
        keyword_ranked = top_ranked(bm25, config.CANDIDATES_PER_SEARCH)

        if mode == "keyword":
            ranked = keyword_ranked
        elif mode == "semantic":
            ranked = semantic_ranked
        else:
            ranked = rrf_fuse([keyword_ranked, semantic_ranked])

        return [Candidate(index=i, cosine=float(cosine[i]), bm25=float(bm25[i]), fused=score)
                for i, score in ranked[:top_n]]

    def multi_search(self, queries: List[str], mode: str = "hybrid",
                     top_n: int = config.RERANK_CANDIDATES) -> List[Candidate]:
        """Search each query (main + sub-queries for comparisons) and fuse the result lists by rank,
        so every side of a comparison gets candidates."""
        queries = list(dict.fromkeys(q for q in queries if q))
        if len(queries) == 1:
            return self.search(queries[0], mode, top_n)
        per_query = [self.search(q, mode, config.CANDIDATES_PER_SEARCH) for q in queries]
        by_index = {}
        for cands in per_query:
            for c in cands:
                best = by_index.get(c.index)
                if best is None or c.cosine > best.cosine:
                    by_index[c.index] = c
        fused = rrf_fuse([[(c.index, c.fused) for c in cands] for cands in per_query])
        return [Candidate(index=i, cosine=by_index[i].cosine, bm25=by_index[i].bm25, fused=score)
                for i, score in fused[:top_n]]


_retrievers: dict = {}


def get_retriever(store: Store, client: MistralClient) -> Retriever:
    """One retriever per store, so the keyword index is built once and reused until the store changes."""
    key = id(store)
    if key not in _retrievers:
        _retrievers[key] = Retriever(store, client)
    return _retrievers[key]
