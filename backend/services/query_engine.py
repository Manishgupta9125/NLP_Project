from __future__ import annotations

import asyncio
import re
from typing import Any, Dict, List, Optional

import numpy as np
from loguru import logger
from sqlalchemy import create_engine, text

from backend.app_state import state
from backend.api.models.query_models import QueryResponse, SQLResult, DocHit


def _normalize_sqlite_url(url: str) -> str:
    # Use sync driver for discovery/execution even if aiosqlite provided
    if url.startswith("sqlite+aiosqlite"):
        return url.replace("sqlite+aiosqlite", "sqlite+pysqlite", 1)
    return url


class QueryEngine:
    def __init__(self):
        pass

    async def run_query(self, query: str, top_k: int = 5) -> QueryResponse:
        if not query or not query.strip():
            raise ValueError("Empty query")

        classification = self._classify(query)
        sql_text: Optional[str] = None
        sql_rows: List[Dict[str, Any]] = []
        doc_hits: List[DocHit] = []

        # Try SQL when appropriate and when DB is connected and we have schema
        if classification in ("sql", "hybrid") and state.db_url and state.discovered_schema:
            sql_text = self._generate_sql(query, state.discovered_schema)
            if sql_text:
                try:
                    sql_rows = await asyncio.to_thread(self._execute_sql, sql_text)
                except Exception:
                    logger.exception("SQL execution failed for generated SQL")

        # Try document search if we have an index
        if classification in ("documents", "hybrid") and state.vector_index is not None:
            try:
                doc_hits = await self._doc_search(query, top_k=top_k)
            except Exception:
                logger.exception("Document search failed")

        source = (
            "hybrid"
            if sql_rows and doc_hits
            else ("sql" if sql_rows else ("documents" if doc_hits else classification))
        )

        metrics = {
            "classification": classification,
            "cache_hits": state.metrics.get("cache_hits", 0),
            "avg_latency_ms": state.metrics.get("avg_latency_ms", 0.0),
        }

        return QueryResponse(
            source=source,
            sql_result=SQLResult(sql=sql_text, rows=sql_rows) if sql_text else None,
            doc_hits=doc_hits if doc_hits else None,
            metrics=metrics,
        )

    def _classify(self, query: str) -> str:
        q = query.lower()
        sql_cues = [
            "employee", "department", "salary", "hired", "joined", "top", "average", "avg",
        ]
        doc_cues = ["resume", "cv", "document", "mention", "text", "pdf"]
        sql_score = sum(1 for c in sql_cues if c in q)
        doc_score = sum(1 for c in doc_cues if c in q)
        if sql_score and doc_score:
            return "hybrid"
        if sql_score:
            return "sql"
        if doc_score:
            return "documents"
        # default to hybrid to maximize recall
        return "hybrid"

    def _generate_sql(self, query: str, schema: Dict[str, Any]) -> Optional[str]:
        q = query.lower()
        # Heuristic SQL generation for common patterns over employees-like schema
        # Try to find likely table names
        tables = list(schema.get("tables", {}).keys())
        employees_table = None
        departments_table = None
        for t in tables:
            if re.search(r"employee", t, re.I):
                employees_table = t
            if re.search(r"dept|department", t, re.I):
                departments_table = t
        # Fallback to first table
        if not employees_table and tables:
            employees_table = tables[0]

        if not employees_table:
            return None

        # Columns heuristic
        cols = {c["name"].lower(): c["name"] for c in schema["tables"][employees_table]["columns"]}

        def has_col(name_like: str) -> Optional[str]:
            for k, v in cols.items():
                if name_like in k:
                    return v
            return None

        hired_col = has_col("hire") or has_col("joined") or has_col("start") or has_col("date")
        dept_col = has_col("dept") or has_col("department")
        salary_col = has_col("salary") or has_col("comp") or has_col("pay")
        title_col = has_col("title") or has_col("role") or has_col("position")
        skills_col = has_col("skills") or has_col("skill")
        name_col = has_col("name") or has_col("full") or has_col("employee")

        # Pattern: "hired this year"
        if "hired this year" in q or ("hire" in q and "this year" in q):
            if hired_col:
                return f"SELECT * FROM {employees_table} WHERE strftime('%Y', {hired_col}) = strftime('%Y', 'now')"

        # Pattern: average salary by department
        if ("average" in q or "avg" in q) and "salary" in q and ("dept" in q or "department" in q):
            if salary_col and dept_col:
                return f"SELECT {dept_col} AS department, AVG({salary_col}) AS avg_salary FROM {employees_table} GROUP BY {dept_col} ORDER BY avg_salary DESC"

        # Pattern: find python developers in engineering
        if ("python" in q) and ("developer" in q or "engineer" in q) and ("engineering" in q):
            conds = []
            if title_col:
                conds.append(f"LOWER({title_col}) LIKE '%developer%'")
            if dept_col:
                conds.append(f"LOWER({dept_col}) LIKE '%engineering%'")
            if skills_col:
                conds.append(f"LOWER({skills_col}) LIKE '%python%'")
            if conds:
                return f"SELECT * FROM {employees_table} WHERE " + " AND ".join(conds)

        # Pattern: top 3 highest paid employees
        if ("top" in q and "highest" in q and "paid" in q) or ("top 3" in q and "salary" in q):
            if salary_col:
                return f"SELECT * FROM {employees_table} ORDER BY {salary_col} DESC LIMIT 3"

        # Pattern: resumes mentioning JavaScript -> not SQL unless skills column exists
        if ("resume" in q or "resumes" in q) and ("javascript" in q):
            if skills_col:
                return f"SELECT * FROM {employees_table} WHERE LOWER({skills_col}) LIKE '%javascript%'"

        # Generic fallback: simple select limit
        return f"SELECT * FROM {employees_table} LIMIT 50"

    def _execute_sql(self, sql: str) -> List[Dict[str, Any]]:
        if not state.db_url:
            raise RuntimeError("Database not connected")
        url = _normalize_sqlite_url(state.db_url)
        engine = create_engine(url)
        try:
            with engine.connect() as conn:
                result = conn.execute(text(sql))
                rows = [dict(r._mapping) for r in result]
            state.metrics["query_count"] = state.metrics.get("query_count", 0) + 1
            return rows
        finally:
            try:
                engine.dispose()
            except Exception:
                pass

    async def _doc_search(self, query: str, top_k: int = 5) -> List[DocHit]:
        from sklearn.metrics.pairwise import cosine_similarity

        if state.embedding_model is None or state.vector_index is None:
            return []
        q_emb = await asyncio.to_thread(state.embedding_model.encode, [query], normalize_embeddings=True)
        if not isinstance(q_emb, np.ndarray):
            q_emb = np.array(q_emb, dtype=np.float32)
        else:
            q_emb = q_emb.astype(np.float32)

        # FAISS IP with normalized embeddings approximates cosine sim
        import faiss  # type: ignore

        D, I = state.vector_index.search(q_emb, top_k)
        hits: List[DocHit] = []
        for score, idx in zip(D[0], I[0]):
            if idx == -1:
                continue
            text = state.doc_store["chunks"][idx]
            meta = state.doc_store["metas"][idx]
            hits.append(
                DocHit(
                    doc_id=f"{meta.get('file_id')}::{meta.get('chunk_index')}",
                    score=float(score),
                    text_preview=(text[:300] + ("..." if len(text) > 300 else "")),
                    metadata=meta,
                )
            )
        return hits
