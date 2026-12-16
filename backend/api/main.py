from fastapi import FastAPI, Query, HTTPException
from urllib.error import URLError
from ingestion.pubmed import search_literature
from db.repository import save_publications
from sqlalchemy.exc import SQLAlchemyError
from retrieval.semantic_search import search_semantic
from api.research import router as research_router
from fastapi.middleware.cors import CORSMiddleware

# Initialize API
app = FastAPI(title="Research Engine API")
app.include_router(research_router)

# Allow requests from the local Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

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


@app.get("/search/semantic")
def semantic_search(query: str, limit: int = Query(10, ge=1, le=100)):
    try:
        results = search_semantic(query, limit)
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable")

    papers = []

    for paper, distance in results:
        papers.append({
            "pmid": paper.pmid,
            "title": paper.title,
            "abstract": paper.abstract,
            "authors": paper.authors,
            "journal": paper.journal,
            "year": paper.year,
            "doi": paper.doi,
            "url": paper.url,
            "score": float(1 - distance)
        })

    return {
        "query": query,
        "count": len(papers),
        "papers": papers
    }