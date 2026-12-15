from typing import TypedDict
from generation.schemas import ResearchReport


# Shared research workflow state
class ResearchState(TypedDict, total=False):
    query: str
    search_query: str
    limit: int
    results: list
    context: str
    report: ResearchReport | None
    errors: list[str]
    attempts: int
    retrieval_attempts: int
    evidence_sufficient: bool
    evidence_feedback: str
    status: str