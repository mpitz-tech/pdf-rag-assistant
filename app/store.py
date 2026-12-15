"""The knowledge base on disk: no vector database, just two files.

- data/index/chunks.json      chunk text + metadata, plus a registry of ingested documents
- data/index/embeddings.npy   one unit-length vector per chunk, in the same order

Vectors are normalized when stored, so cosine similarity is a single matrix-vector product.
"""

import json
import os
import threading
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
        self.version = 0                  # bumped on every change; caches (keyword index) key on it
        self._lock = threading.RLock()    # uploads and deletes can arrive while questions are answered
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
        """Write to temporary files, then rename, so a crash mid-save can't corrupt the index."""
        self.dir.mkdir(parents=True, exist_ok=True)
        meta = {"documents": self.documents, "chunks": [asdict(c) for c in self.chunks]}
        tmp_meta, tmp_emb = self.dir / "chunks.json.tmp", self.dir / "embeddings.tmp.npy"
        tmp_meta.write_text(json.dumps(meta))
        np.save(tmp_emb, self.embeddings)
        os.replace(tmp_meta, self.dir / "chunks.json")
        os.replace(tmp_emb, self.dir / "embeddings.npy")

    # ---- Writes -----------------------------------------------------------------------
    def has_document(self, doc_id: str) -> bool:
        return doc_id in self.documents

    def add_document(self, doc_id: str, info: dict, chunks: List[Chunk], vectors: List[List[float]]) -> None:
        matrix = np.asarray(vectors, dtype=np.float32)
        matrix /= np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-12
        with self._lock:
            # Build new objects and swap them in, so a question being answered keeps a consistent view.
            self.embeddings = matrix if self.embeddings.size == 0 else np.vstack([self.embeddings, matrix])
            self.chunks = self.chunks + chunks
            self.documents = {**self.documents, doc_id: info}
            self.version += 1
            self.save()

    def remove_document(self, doc_id: str) -> bool:
        with self._lock:
            if doc_id not in self.documents:
                return False
            keep = [i for i, c in enumerate(self.chunks) if c.doc_id != doc_id]
            self.embeddings = self.embeddings[keep] if keep else np.zeros((0, 0), dtype=np.float32)
            self.chunks = [self.chunks[i] for i in keep]
            self.documents = {d: info for d, info in self.documents.items() if d != doc_id}
            self.version += 1
            self.save()
            return True

    def snapshot(self):
        """Chunks and embeddings that belong together (taken under the lock)."""
        with self._lock:
            return self.chunks, self.embeddings, self.version

    # ---- Reads ------------------------------------------------------------------------
    def cosine_scores(self, query_vector: List[float]) -> np.ndarray:
        """Cosine similarity of the query against every chunk."""
        if self.embeddings.size == 0:
            return np.zeros(0, dtype=np.float32)
        q = np.asarray(query_vector, dtype=np.float32)
        q /= np.linalg.norm(q) + 1e-12
        return self.embeddings @ q
