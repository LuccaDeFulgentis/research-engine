from beir import util
from beir.datasets.data_loader import GenericDataLoader

# Download biomedical retrieval dataset
def download_dataset():
    url = "https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/nfcorpus.zip"
    return util.download_and_unzip(url, "datasets")

# Load training data
if __name__ == "__main__":
    path = download_dataset()

    corpus, queries, qrels = GenericDataLoader(
        data_folder=path
    ).load(split="train")

    print("Documents:", len(corpus))
    print("Queries:", len(queries))
    print("Labeled queries:", len(qrels))