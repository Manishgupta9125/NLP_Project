from fastapi import APIRouter, HTTPException
from loguru import logger

from backend.api.models.query_models import NLQueryRequest, QueryResponse
from backend.services.query_engine import QueryEngine

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def process_query(payload: NLQueryRequest):
    try:
        engine = QueryEngine()
        result = await engine.run_query(payload.query, top_k=payload.top_k)
        return result
    except Exception as e:
        logger.exception("Query processing failed")
        raise HTTPException(status_code=400, detail=str(e))
