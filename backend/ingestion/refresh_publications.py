from db.repository import get_publications, save_publications
from ingestion.pubmed import fetch_papers, normalize_papers

def refresh_publications():
    papers = get_publications()
    paper_ids = [paper.pmid for paper in papers]

    raw_papers = fetch_papers(paper_ids)
    updated_papers = normalize_papers(raw_papers)

    save_publications(updated_papers)

    print(f"Refreshed {len(updated_papers)} publications")

if __name__ == "__main__":
    refresh_publications()