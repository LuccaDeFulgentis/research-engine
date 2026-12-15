from collections import Counter
from pathlib import Path
import csv

DATASET_PATH = Path(__file__).resolve().parents[1] / "datasets" / "nfcorpus"


# Inspect original relevance labels
def inspect_dataset():
    for split in ["train", "dev", "test"]:
        path = DATASET_PATH / "qrels" / f"{split}.tsv"

        with open(path, encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter="\t")
            scores = Counter(int(row["score"]) for row in reader)

        print(f"\nSplit: {split}")
        print("Relevance distribution:", dict(sorted(scores.items())))
        print("Total judgments:", sum(scores.values()))


if __name__ == "__main__":
    inspect_dataset()