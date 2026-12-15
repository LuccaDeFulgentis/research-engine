from ingestion.pubmed import search_literature
from db.repository import save_publications

# Define medical research topics
topics = [
    "Alzheimer disease MRI",
    "Diabetic retinopathy",
    "Breast cancer imaging",
    "Cardiovascular disease biomarkers",
    "Lung cancer diagnosis"
]


# Ingest publications across medical topics
def ingest_publications():
    for topic in topics:
        papers = search_literature(topic, 100)
        save_publications(papers)

        print(f"Ingested {len(papers)} publications: {topic}")


if __name__ == "__main__":
    ingest_publications()