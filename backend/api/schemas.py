from datetime import datetime
from pydantic import BaseModel, Field
from generation.schemas import ResearchReport


# Incoming research request
class ResearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    limit: int = Field(default=5, ge=1, le=20)


# Research job submission response
class ResearchJobResponse(BaseModel):
    id: str
    status: str


# Research job status and results
class ResearchStatusResponse(BaseModel):
    id: str
    query: str
    status: str
    attempts: int
    error: str | None = None
    report: ResearchReport | None = None
    created_at: datetime
    updated_at: datetime