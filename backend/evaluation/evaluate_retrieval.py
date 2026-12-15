import json
import argparse
from time import perf_counter
from retrieval.semantic_search import search_semantic
from retrieval.bm25_search import search_bm25, build_bm25_index
from retrieval.hybrid_search import search_hybrid
from retrieval.reranker import search_reranked


# Evaluate retrieval across test queries
def evaluate_retrieval(method):
    with open("evaluation_queries.json", encoding="utf-8") as file:
        queries = json.load(file)

    with open("relevance_labels.json", encoding="utf-8") as file:
        labels = json.load(file)

    precisions = []
    reciprocal_ranks = []
    latencies = []

    # Build BM25 index once
    index = build_bm25_index() if method != "semantic" else None

    print(f"Retrieval method: {method}")

    for query in queries:
        start = perf_counter()

        # Select retrieval method
        if method == "semantic":
            results = search_semantic(query, 5)
        elif method == "bm25":
            results = search_bm25(query, 5, index)
        elif method == "hybrid":
            results = search_hybrid(query, 5, index)
        else:
            results = search_reranked(query, 5, index)

        latency = perf_counter() - start

        print(f"\nQuery: {query}")

        # Display publications for relevance labeling
        for rank, (paper, score) in enumerate(results, 1):
            if method == "semantic":
                score = 1 - score

            print(f"\n{rank}. {paper.title}")
            print(f"PMID: {paper.pmid}")
            print(f"Score: {score:.4f}")
            print(f"Abstract: {paper.abstract}")

        query_labels = labels.get(query, {})

        # Skip queries with incomplete labels
        if len(results) < 5 or any(
            paper.pmid not in query_labels for paper, _ in results
        ):
            print("Incomplete relevance labels")
            continue

        relevance = [
            query_labels[paper.pmid] for paper, _ in results
        ]

        # Calculate evaluation metrics
        precision = sum(relevance) / 5
        reciprocal_rank = 0

        for rank, relevant in enumerate(relevance, 1):
            if relevant == 1:
                reciprocal_rank = 1 / rank
                break

        precisions.append(precision)
        reciprocal_ranks.append(reciprocal_rank)
        latencies.append(latency)

        print(f"\nPrecision@5: {precision:.4f}")
        print(f"Reciprocal Rank: {reciprocal_rank:.4f}")
        print(f"Latency: {latency:.4f}s")

    # Display evaluation summary
    if precisions:
        print("\n--- Evaluation Summary ---")
        print(f"Method: {method}")
        print(f"Evaluated queries: {len(precisions)}/{len(queries)}")
        print(f"Mean Precision@5: {sum(precisions) / len(precisions):.4f}")
        print(f"MRR@5: {sum(reciprocal_ranks) / len(reciprocal_ranks):.4f}")
        print(f"Mean Latency: {sum(latencies) / len(latencies):.4f}s")
    else:
        print("No fully labeled queries available.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--method",
        choices=["semantic", "bm25", "hybrid", "reranked"],
        default="semantic"
    )
    args = parser.parse_args()

    evaluate_retrieval(args.method)