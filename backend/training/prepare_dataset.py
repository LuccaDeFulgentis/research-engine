import json
import random
import re
from pathlib import Path
from beir.datasets.data_loader import GenericDataLoader
from rank_bm25 import BM25Okapi

DATASET_PATH = Path(__file__).resolve().parents[1] / "datasets" / "nfcorpus"


# Tokenize text for BM25
def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


# Prepare labeled training pairs
def prepare_dataset():
    random.seed(42)

    corpus, queries, qrels = GenericDataLoader(
        data_folder=str(DATASET_PATH)
    ).load(split="train")

    document_ids = list(corpus.keys())

    documents = [
        f"{corpus[doc_id]['title']}\n\n{corpus[doc_id]['text']}"
        for doc_id in document_ids
    ]

    document_map = dict(zip(document_ids, documents))

    # Build BM25 index
    bm25 = BM25Okapi([tokenize(doc) for doc in documents])

    examples = []

    for query_id, relevance in qrels.items():
        query = queries[query_id]

        # Identify relevant documents
        positive_ids = {
            doc_id for doc_id, score in relevance.items()
            if score > 0 and doc_id in corpus
        }

        if not positive_ids:
            continue

        # Select hard negatives
        scores = bm25.get_scores(tokenize(query))

        ranked_ids = sorted(
            zip(document_ids, scores),
            key=lambda result: result[1],
            reverse=True
        )

        hard_negatives = [
            doc_id for doc_id, score in ranked_ids
            if doc_id not in positive_ids
        ][:len(positive_ids)]

        # Select random negatives
        negative_pool = [
            doc_id for doc_id in document_ids
            if doc_id not in positive_ids
            and doc_id not in hard_negatives
        ]

        random_negatives = random.sample(
            negative_pool,
            min(len(positive_ids), len(negative_pool))
        )

        # Create labeled examples
        for doc_id in sorted(positive_ids):
            examples.append({
                "query": query,
                "document": document_map[doc_id],
                "label": 1
            })

        for doc_id in hard_negatives + random_negatives:
            examples.append({
                "query": query,
                "document": document_map[doc_id],
                "label": 0
            })

    random.shuffle(examples)

    # Save training examples
    output_path = DATASET_PATH / "training_pairs.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(examples, file, indent=2)

    print("Total examples:", len(examples))
    print("Positive examples:", sum(e["label"] == 1 for e in examples))
    print("Negative examples:", sum(e["label"] == 0 for e in examples))


if __name__ == "__main__":
    prepare_dataset()