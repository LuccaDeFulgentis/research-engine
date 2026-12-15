from sentence_transformers import CrossEncoder
from retrieval.hybrid_search import search_hybrid, build_bm25_index


# Load pretrained reranking model
model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")


# Rerank publications using query-document pairs
def rerank(query: str, results, limit: int = 10):
    if not results:
        return []

    papers = [paper for paper, _ in results]

    pairs = [
        (query, f"{paper.title}\n\n{paper.abstract}")
        for paper in papers
    ]

    scores = model.predict(pairs)

    ranked_results = sorted(
        zip(papers, scores),
        key=lambda result: result[1],
        reverse=True
    )

    return ranked_results[:limit]


# Retrieve candidates and rerank
def search_reranked(query: str, limit: int = 10, index=None):
    candidates = search_hybrid(query, max(20, limit), index)

    return rerank(query, candidates, limit)


if __name__ == "__main__":
    index = build_bm25_index()

    results = search_reranked(
        "Troponin as a cardiovascular biomarker", 5, index
    )

    for paper, score in results:
        print(f"{score:.4f} | {paper.title}")