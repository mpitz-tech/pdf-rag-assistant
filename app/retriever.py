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
        self._bm25_size = -1

    def _keyword_index(self) -> BM25:
        if self._bm25 is None or self._bm25_size != len(self.store.chunks):
            texts = [embedding_text(c.doc_name, c.text) for c in self.store.chunks]
            self._bm25, self._bm25_size = BM25(texts), len(texts)
        return self._bm25

    def search(self, query: str, mode: str = "hybrid",
               top_n: int = config.RERANK_CANDIDATES) -> List[Candidate]:
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if not self.store.chunks:
            return []

        cosine = self.store.cosine_scores(self.client.embed([query])[0])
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
