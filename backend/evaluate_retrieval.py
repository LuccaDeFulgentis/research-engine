import json
from time import perf_counter
from retrieval import search_semantic


# Evaluate semantic retrieval across test queries
def evaluate_retrieval():
    with open("evaluation_queries.json") as file:
        queries = json.load(file)

    with open("relevance_labels.json") as file:
        labels = json.load(file)

    precisions = []
    reciprocal_ranks = []
    latencies = []

    for query in queries:
        start = perf_counter()
        results = search_semantic(query, 5)
        latency = perf_counter() - start

        print(f"\nQuery: {query}")

        # Display publications for relevance labeling
        for rank, (paper, distance) in enumerate(results, 1):
            print(f"\n{rank}. {paper.title}")
            print(f"PMID: {paper.pmid}")
            print(f"Score: {1 - distance:.4f}")
            print(f"Abstract: {paper.abstract}")

        query_labels = labels.get(query, {})

        # Skip queries with incomplete relevance labels
        if len(results) < 5 or any(
            paper.pmid not in query_labels for paper, _ in results
        ):
            print("Incomplete relevance labels")
            continue

        relevance = [
            query_labels[paper.pmid] for paper, _ in results
        ]

        # Calculate precision and reciprocal rank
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

    # Calculate average performance
    if precisions:
        print("\n--- Evaluation Summary ---")
        print(f"Evaluated queries: {len(precisions)}/{len(queries)}")
        print(f"Mean Precision@5: {sum(precisions) / len(precisions):.4f}")
        print(f"MRR@5: {sum(reciprocal_ranks) / len(reciprocal_ranks):.4f}")
        print(f"Mean Latency: {sum(latencies) / len(latencies):.4f}s")
    else:
        print("No fully labeled queries available.")


if __name__ == "__main__":
    evaluate_retrieval()