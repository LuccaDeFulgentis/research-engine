import re
import argparse
from pathlib import Path
from beir.datasets.data_loader import GenericDataLoader
from beir.retrieval.evaluation import EvaluateRetrieval
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

DATASET_PATH = Path(__file__).resolve().parents[1] / "datasets" / "nfcorpus"
BASE_MODEL = "cross-encoder/ms-marco-MiniLM-L6-v2"


# Tokenize text for BM25
def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


# Evaluate cross-encoder performance
def evaluate_model(model_name, split):
    corpus, queries, qrels = GenericDataLoader(
        data_folder=str(DATASET_PATH)
    ).load(split=split)

    model = CrossEncoder(model_name, device="cuda")

    document_ids = list(corpus.keys())

    documents = [
        f"{corpus[doc_id]['title']}\n\n{corpus[doc_id]['text']}"
        for doc_id in document_ids
    ]

    bm25 = BM25Okapi([tokenize(doc) for doc in documents])

    results = {}

    # Retrieve and rerank candidates
    for index, (query_id, query) in enumerate(queries.items(), 1):
        scores = bm25.get_scores(tokenize(query))

        candidate_indices = scores.argsort()[::-1][:100]

        pairs = [
            (query, documents[i])
            for i in candidate_indices
        ]

        reranked_scores = model.predict(
            pairs,
            batch_size=32,
            show_progress_bar=False
        )

        results[query_id] = {
            document_ids[i]: float(score)
            for i, score in zip(candidate_indices, reranked_scores)
        }

        if index % 25 == 0:
            print(f"Evaluated {index}/{len(queries)} queries")

    # Calculate retrieval metrics
    ndcg, mean_ap, recall, precision = EvaluateRetrieval.evaluate(
        qrels, results, [5, 10, 100]
    )

    print("\nModel:", model_name)
    print("Split:", split)
    print("NDCG:", ndcg)
    print("MAP:", mean_ap)
    print("Recall:", recall)
    print("Precision:", precision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=BASE_MODEL)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()

    evaluate_model(args.model, args.split)