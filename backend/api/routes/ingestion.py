from typing import List

from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi import BackgroundTasks
from loguru import logger

from backend.app_state import state
from backend.api.models.ingestion_models import DatabaseConnectRequest, IngestionStatusResponse
from backend.services.schema_discovery import SchemaDiscovery
from backend.services.document_processor import DocumentProcessor

router = APIRouter()


@router.post("/database")
async def connect_database(payload: DatabaseConnectRequest):
    try:
        state.db_url = payload.connection_string
        disc = SchemaDiscovery(db_url=state.db_url)
        schema = await disc.discover()
        state.discovered_schema = schema
        return {"message": "Schema discovered", "schema": schema}
    except Exception as e:
        logger.exception("Database connection/discovery failed")
        raise HTTPException(status_code=400, detail=str(e))


async def _process_docs(files: List[UploadFile]):
    proc = DocumentProcessor()
    await proc.ensure_model()
    for f in files:
        try:
            state.doc_processing["in_progress"] += 1
            await proc.process_file(f)
            state.doc_processing["processed"] += 1
        except Exception:
            logger.exception("Failed processing {}", f.filename)
            state.doc_processing["failed"] += 1
        finally:
            state.doc_processing["in_progress"] -= 1


@router.post("/documents")
async def upload_documents(background_tasks: BackgroundTasks, files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    background_tasks.add_task(_process_docs, files)
    return {"message": "Documents accepted for processing", "count": len(files)}


@router.get("/status", response_model=IngestionStatusResponse)
async def ingestion_status():
    return IngestionStatusResponse(**state.doc_processing)
