import json
import random
from pathlib import Path
from beir.datasets.data_loader import GenericDataLoader

DATASET_PATH = Path(__file__).resolve().parents[1] / "datasets" / "nfcorpus"


# Prepare training pairs using random negatives
def prepare_dataset():
    random.seed(42)

    corpus, queries, qrels = GenericDataLoader(
        data_folder=str(DATASET_PATH)
    ).load(split="train")

    document_ids = list(corpus.keys())

    document_map = {
        doc_id: f"{doc['title']}\n\n{doc['text']}"
        for doc_id, doc in corpus.items()
    }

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

        # Sample random negatives
        negative_pool = [
            doc_id for doc_id in document_ids
            if doc_id not in positive_ids
        ]

        negative_ids = random.sample(
            negative_pool,
            min(2 * len(positive_ids), len(negative_pool))
        )

        # Create positive examples
        for doc_id in sorted(positive_ids):
            examples.append({
                "query": query,
                "document": document_map[doc_id],
                "label": 1
            })

        # Create negative examples
        for doc_id in negative_ids:
            examples.append({
                "query": query,
                "document": document_map[doc_id],
                "label": 0
            })

    random.shuffle(examples)

    # Save training examples
    output_path = DATASET_PATH / "random_training_pairs.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(examples, file, indent=2)

    print("Total examples:", len(examples))
    print("Positive examples:", sum(e["label"] == 1 for e in examples))
    print("Negative examples:", sum(e["label"] == 0 for e in examples))


if __name__ == "__main__":
    prepare_dataset()