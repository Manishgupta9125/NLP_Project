from __future__ import annotations

import asyncio
import io
import os
import uuid
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd
import pdfplumber
from docx import Document as DocxDocument
from loguru import logger
from sentence_transformers import SentenceTransformer

from backend.app_state import state


def _chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> List[str]:
    text = text.strip().replace("\r", " ")
    chunks = []
    i = 0
    n = len(text)
    while i < n:
        j = min(i + chunk_size, n)
        chunk = text[i:j]
        if chunk.strip():
            chunks.append(chunk)
        i = j - overlap if j - overlap > i else j
    return chunks


class DocumentProcessor:
    def __init__(self):
        cfg = state.config.get("documents", {})
        self.storage_dir = Path(cfg.get("storage_path", "./storage/documents"))
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.model_name = state.config.get("embeddings", {}).get(
            "model_name", "sentence-transformers/all-MiniLM-L6-v2"
        )

    async def ensure_model(self):
        if state.embedding_model is None:
            if os.getenv("FAST_TEST") == "1":
                # Lightweight hashing encoder to avoid network download
                class HashingEncoder:
                    def __init__(self, dim: int = 384):
                        self.dim = dim

                    def encode(self, texts, normalize_embeddings: bool = True):
                        if isinstance(texts, str):
                            texts = [texts]
                        arr = np.zeros((len(texts), self.dim), dtype=np.float32)
                        for i, t in enumerate(texts):
                            h = abs(hash(t))
                            rng = np.random.default_rng(h % (2**32))
                            v = rng.standard_normal(self.dim).astype(np.float32)
                            if normalize_embeddings:
                                v /= max(np.linalg.norm(v), 1e-6)
                            arr[i] = v
                        return arr

                state.embedding_model = HashingEncoder()
                logger.info("FAST_TEST=1: Using HashingEncoder instead of SentenceTransformer")
            else:
                logger.info("Loading embedding model: {}", self.model_name)
                state.embedding_model = await asyncio.to_thread(
                    SentenceTransformer, self.model_name
                )
                logger.info("Embedding model loaded")

        # Lazy-init FAISS index
        if state.vector_index is None:
            dim = 384
            try:
                if os.getenv("FAST_TEST") == "1":
                    raise ImportError("Skip FAISS in FAST_TEST mode")
                import faiss
                state.vector_index = faiss.IndexFlatIP(dim)
                state.doc_store.setdefault("chunks", [])
                state.doc_store.setdefault("metas", [])
                state.doc_store.setdefault("embeddings", None)
                logger.info("Initialized FAISS index with dim {}", dim)
            except Exception:
                # Numpy fallback index
                class NumpyIPIndex:
                    def __init__(self, dim: int):
                        self.dim = dim
                        self.mat = None  # np.ndarray [n, dim]

                    def add(self, xb: np.ndarray):
                        if self.mat is None:
                            self.mat = xb.copy().astype(np.float32)
                        else:
                            self.mat = np.vstack([self.mat, xb.astype(np.float32)])

                    def search(self, q: np.ndarray, k: int):
                        if self.mat is None or self.mat.shape[0] == 0:
                            D = np.full((q.shape[0], k), -1.0, dtype=np.float32)
                            I = np.full((q.shape[0], k), -1, dtype=np.int64)
                            return D, I
                        sims = (q @ self.mat.T)
                        idx = np.argsort(-sims, axis=1)[:, :k]
                        D = np.take_along_axis(sims, idx, axis=1)
                        return D.astype(np.float32), idx.astype(np.int64)

                state.vector_index = NumpyIPIndex(dim)
                state.doc_store.setdefault("chunks", [])
                state.doc_store.setdefault("metas", [])
                state.doc_store.setdefault("embeddings", None)
                logger.info("Initialized numpy IP index with dim {} (FAISS unavailable)", dim)

    async def process_file(self, upload_file):
        await self.ensure_model()

        filename = upload_file.filename
        ext = os.path.splitext(filename)[1].lower()
        content = await upload_file.read()

        # Persist original file
        file_id = str(uuid.uuid4())
        out_path = self.storage_dir / f"{file_id}{ext}"
        with open(out_path, "wb") as f:
            f.write(content)

        # Extract text
        text = ""
        try:
            if ext == ".pdf":
                text = await asyncio.to_thread(self._read_pdf, content)
            elif ext == ".docx":
                text = await asyncio.to_thread(self._read_docx, content)
            elif ext in (".txt", ".md"):
                text = content.decode("utf-8", errors="ignore")
            elif ext == ".csv":
                text = await asyncio.to_thread(self._read_csv, content)
            else:
                # treat as text fallback
                text = content.decode("utf-8", errors="ignore")
        except Exception:
            logger.exception("Failed to parse {}", filename)
            raise

        chunks = _chunk_text(text)
        if not chunks:
            logger.warning("No text extracted from {}", filename)
            return

        # Embed and add to FAISS
        embeddings = await asyncio.to_thread(state.embedding_model.encode, chunks, normalize_embeddings=True)
        if not isinstance(embeddings, np.ndarray):
            embeddings = np.array(embeddings, dtype=np.float32)
        else:
            embeddings = embeddings.astype(np.float32)

        state.vector_index.add(embeddings)
        for i, ch in enumerate(chunks):
            state.doc_store["chunks"].append(ch)
            state.doc_store["metas"].append({
                "file_id": file_id,
                "filename": filename,
                "chunk_index": i,
                "path": str(out_path),
            })
        logger.info("Processed file {} -> {} chunks", filename, len(chunks))

    def _read_pdf(self, content: bytes) -> str:
        text_parts: List[str] = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                t = page.extract_text() or ""
                if t:
                    text_parts.append(t)
        return "\n".join(text_parts)

    def _read_docx(self, content: bytes) -> str:
        f = io.BytesIO(content)
        doc = DocxDocument(f)
        return "\n".join(p.text for p in doc.paragraphs)

    def _read_csv(self, content: bytes) -> str:
        f = io.BytesIO(content)
        df = pd.read_csv(f)
        return df.to_csv(index=False)
