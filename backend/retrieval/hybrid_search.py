from retrieval.semantic_search import search_semantic
from retrieval.bm25_search import search_bm25, build_bm25_index


# Combine rankings using reciprocal rank fusion
def reciprocal_rank_fusion(rankings, k=60):
    scores = {}
    publications = {}

    for results in rankings:
        for rank, (paper, _) in enumerate(results, 1):
            pmid = paper.pmid
            publications[pmid] = paper

            scores[pmid] = scores.get(pmid, 0) + 1 / (k + rank)

    # Sort publications by fused score
    ranked_pmids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return [
        (publications[pmid], scores[pmid])
        for pmid in ranked_pmids
    ]


# Combine semantic and BM25 retrieval
def search_hybrid(query: str, limit: int = 10, index=None):
    candidate_limit = max(20, limit)

    semantic_results = search_semantic(query, candidate_limit)
    bm25_results = search_bm25(query, candidate_limit, index)

    results = reciprocal_rank_fusion([
        semantic_results,
        bm25_results
    ])

    return results[:limit]


if __name__ == "__main__":
    index = build_bm25_index()
    results = search_hybrid("Troponin as a cardiovascular biomarker", 5, index)

    for paper, score in results:
        print(f"{score:.4f} | {paper.title}")