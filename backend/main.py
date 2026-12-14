from fastapi import FastAPI, Query, HTTPException
from urllib.error import URLError
from pubmed import search_literature

# Initialize API
app = FastAPI(title="Research Engine API")


# Root endpoint
@app.get("/")
def root():
    return {"message": "Research Engine API"}


# Literature search endpoint
@app.get("/search")
def search(query: str, limit: int = Query(10, ge=1, le=100)):

    # Retrieve publications and handle connection errors
    try:
        papers = search_literature(query, limit)

    except URLError:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve publications from PubMed"
        )

    # Return search results
    return {
        "query": query,
        "count": len(papers),
        "papers": papers
    }