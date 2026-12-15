"""The knowledge base on disk: no vector database, just two files.

- data/index/chunks.json      chunk text + metadata, plus a registry of ingested documents
- data/index/embeddings.npy   one unit-length vector per chunk, in the same order

Vectors are normalized when stored, so cosine similarity is a single matrix-vector product.
"""

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List

import numpy as np

from app import config
from app.chunking import Chunk


class Store:
    def __init__(self, index_dir: Path = config.INDEX_DIR):
        self.dir = Path(index_dir)
        self.chunks: List[Chunk] = []
        self.documents: Dict[str, dict] = {}
        self.embeddings = np.zeros((0, 0), dtype=np.float32)
        self.load()

    # ---- Persistence ------------------------------------------------------------------
    def load(self) -> None:
        meta_path, emb_path = self.dir / "chunks.json", self.dir / "embeddings.npy"
        if not meta_path.exists():
            return
        meta = json.loads(meta_path.read_text())
        self.documents = meta["documents"]
        self.chunks = [Chunk(**c) for c in meta["chunks"]]
        self.embeddings = np.load(emb_path) if emb_path.exists() else np.zeros((0, 0), np.float32)

    def save(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        meta = {"documents": self.documents, "chunks": [asdict(c) for c in self.chunks]}
        (self.dir / "chunks.json").write_text(json.dumps(meta))
        np.save(self.dir / "embeddings.npy", self.embeddings)

    # ---- Writes -----------------------------------------------------------------------
    def has_document(self, doc_id: str) -> bool:
        return doc_id in self.documents

    def add_document(self, doc_id: str, info: dict, chunks: List[Chunk], vectors: List[List[float]]) -> None:
        matrix = np.asarray(vectors, dtype=np.float32)
        matrix /= np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-12
        self.embeddings = matrix if self.embeddings.size == 0 else np.vstack([self.embeddings, matrix])
        self.chunks.extend(chunks)
        self.documents[doc_id] = info
        self.save()

    # ---- Reads ------------------------------------------------------------------------
    def cosine_scores(self, query_vector: List[float]) -> np.ndarray:
        """Cosine similarity of the query against every chunk."""
        if self.embeddings.size == 0:
            return np.zeros(0, dtype=np.float32)
        q = np.asarray(query_vector, dtype=np.float32)
        q /= np.linalg.norm(q) + 1e-12
        return self.embeddings @ q
