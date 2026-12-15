import re
from rank_bm25 import BM25Okapi
from db.repository import get_publications


# Normalize and tokenize text
def tokenize(text: str):
    return re.findall(r"\b\w+\b", text.lower())


# Build BM25 index
def build_bm25_index():
    papers = get_publications()

    if not papers:
        return papers, None

    corpus = [
        tokenize(f"{paper.title} {paper.abstract}")
        for paper in papers
    ]

    return papers, BM25Okapi(corpus)


# Search publications using BM25
def search_bm25(query: str, limit: int = 10, index=None):
    if index is None:
        index = build_bm25_index()

    papers, bm25 = index

    if bm25 is None:
        return []

    scores = bm25.get_scores(tokenize(query))

    results = sorted(
        zip(papers, scores),
        key=lambda result: result[1],
        reverse=True
    )

    return results[:limit]


if __name__ == "__main__":
    index = build_bm25_index()

    results = search_bm25(
        "Troponin as a cardiovascular biomarker", 5, index
    )

    for paper, score in results:
        print(f"{score:.4f} | {paper.title}")