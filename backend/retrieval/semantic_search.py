from retrieval.embeddings import generate_embedding
from db.repository import semantic_search


def search_semantic(query: str, limit: int = 10):
    query_embedding = generate_embedding(query)
    return semantic_search(query_embedding, limit)


if __name__ == "__main__":
    results = search_semantic("Alzheimer MRI", 5)

    for paper, distance in results:
        print(f"{1 - distance:.4f} | {paper.title}")