from pathlib import Path
from typing import Optional


class AppState:
    def __init__(self):
        self.config: dict = {}
        self.metrics = {
            "total_requests": 0,
            "avg_latency_ms": 0.0,
            "cache_hits": 0,
            "cache_misses": 0,
            "query_count": 0,
        }
        # Shared stores filled by services
        self.db_url: Optional[str] = None
        self.discovered_schema: Optional[dict] = None
        self.vector_index = None  # FAISS or numpy index
        self.doc_store = {}  # id -> {text, metadata}
        self.doc_processing = {"in_progress": 0, "processed": 0, "failed": 0}
        self.embedding_model = None
        self.cache = {}
        self.cache_ttl = 600


state = AppState()
