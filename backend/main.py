from fastapi import FastAPI, Query, HTTPException
from urllib.error import URLError
from pubmed import search_literature
from repository import save_publications
from sqlalchemy.exc import SQLAlchemyError

# Initialize API
app = FastAPI(title="Research Engine API")


@app.get("/")
def root():
    return {"message": "Research Engine API"}


@app.get("/search")
def search(query: str, limit: int = Query(10, ge=1, le=100)):
    try:
        papers = search_literature(query, limit)
    except URLError:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve publications from PubMed"
        )

    # Store publications
    try:
        save_publications(papers)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    return {"query": query, "count": len(papers), "papers": papers}