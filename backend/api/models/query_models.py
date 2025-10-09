from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class NLQueryRequest(BaseModel):
    query: str = Field(..., description="Natural language query")
    top_k: int = Field(5, ge=1, le=50)


class SQLResult(BaseModel):
    sql: Optional[str] = None
    rows: List[Dict[str, Any]] = []


class DocHit(BaseModel):
    doc_id: str
    score: float
    text_preview: str
    metadata: Dict[str, Any] = {}


class QueryResponse(BaseModel):
    source: str  # sql | documents | hybrid
    sql_result: Optional[SQLResult] = None
    doc_hits: Optional[List[DocHit]] = None
    metrics: Dict[str, Any] = {}
