from retrieval.embeddings import generate_embedding
from db.repository import get_unembedded_publications, save_embedding


# Generate embeddings for stored publications
def embed_publications():
    papers = get_unembedded_publications()

    for paper in papers:
        text = f"{paper.title}\n\n{paper.abstract}"
        embedding = generate_embedding(text)

        save_embedding(paper.pmid, embedding)

    print(f"Embedded {len(papers)} publications")


if __name__ == "__main__":
    embed_publications()