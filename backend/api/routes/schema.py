from fastapi import APIRouter

from backend.app_state import state

router = APIRouter()


@router.get("/schema")
async def get_schema():
    return {"schema": state.discovered_schema}
