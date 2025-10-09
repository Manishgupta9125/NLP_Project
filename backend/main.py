import asyncio
import os
from pathlib import Path
from typing import Optional

import yaml
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from backend.api.routes.ingestion import router as ingestion_router
from backend.api.routes.query import router as query_router
from backend.api.routes.schema import router as schema_router
from backend.app_state import state


app = FastAPI(title="NLP Query Engine", version="0.1.0")


# CORS for frontend dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    # Load config.yml
    cfg_path = Path(__file__).parent / "config.yml"
    if cfg_path.exists():
        with open(cfg_path, "r", encoding="utf-8") as f:
            state.config = yaml.safe_load(f) or {}
    else:
        state.config = {}
    logger.info("Config loaded: {}", {k: state.config.get(k) for k in ("app", "embeddings", "cache")})

    # Ensure storage dirs
    storage_docs = Path(state.config.get("documents", {}).get("storage_path", "./storage/documents"))
    storage_index = Path(state.config.get("vector_store", {}).get("index_path", "./storage/faiss"))
    storage_docs.mkdir(parents=True, exist_ok=True)
    storage_index.mkdir(parents=True, exist_ok=True)


@app.middleware("http")
async def add_metrics(request, call_next):
    import time
    start = time.perf_counter()
    response = await call_next(request)
    dur_ms = (time.perf_counter() - start) * 1000
    state.metrics["total_requests"] += 1
    # simple running average
    tr = state.metrics["total_requests"]
    state.metrics["avg_latency_ms"] = ((state.metrics["avg_latency_ms"] * (tr - 1)) + dur_ms) / tr
    return response


# Routers
app.include_router(ingestion_router, prefix="/api/ingest", tags=["ingestion"], dependencies=[])
app.include_router(query_router, prefix="/api", tags=["query"], dependencies=[])
app.include_router(schema_router, prefix="/api", tags=["schema"], dependencies=[])


@app.get("/api/health")
async def health():
    return {"status": "ok", "metrics": state.metrics}


# For uvicorn CLI: uvicorn backend.main:app --reload
