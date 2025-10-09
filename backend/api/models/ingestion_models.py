from pydantic import BaseModel, Field


class DatabaseConnectRequest(BaseModel):
    connection_string: str = Field(..., description="SQLAlchemy connection string, e.g., sqlite+aiosqlite:///./demo.db")


class IngestionStatusResponse(BaseModel):
    in_progress: int = 0
    processed: int = 0
    failed: int = 0
