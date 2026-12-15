import pytest
from unittest.mock import patch
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from db.database import Base, DATABASE_URL
from db.models import Publication
from db.repository import (
    save_publications,
    get_publication,
    get_publications,
    get_unembedded_publications,
    save_embedding,
    semantic_search
)

# Configure test database
test_engine = create_engine(
    DATABASE_URL.set(database="research_engine_test")
)
TestSession = sessionmaker(bind=test_engine)

# Sample publication
sample_paper = {
    "pmid": "12345",
    "title": "MRI Research",
    "abstract": "Sample abstract",
    "authors": ["John Smith"],
    "journal": "Medical Imaging",
    "year": 2026,
    "doi": None,
    "url": "https://pubmed.ncbi.nlm.nih.gov/12345/"
}


# Set up and clean up test database
@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(test_engine)

    with patch("db.repository.SessionLocal", TestSession):
        yield

    Base.metadata.drop_all(test_engine)


# Test saving publications
def test_save_publications():
    save_publications([sample_paper])

    with TestSession() as session:
        paper = session.get(Publication, "12345")

        assert paper is not None
        assert paper.title == "MRI Research"
        assert paper.year == 2026


# Test duplicate prevention and updates
def test_duplicate_publications():
    save_publications([sample_paper])

    updated_paper = {
        **sample_paper,
        "title": "Updated MRI Research"
    }

    save_publications([updated_paper])

    with TestSession() as session:
        papers = session.scalars(select(Publication)).all()

        assert len(papers) == 1
        assert papers[0].title == "Updated MRI Research"


# Test empty publications
def test_empty_publications():
    save_publications([])

    with TestSession() as session:
        papers = session.scalars(select(Publication)).all()

        assert len(papers) == 0


# Test retrieving a single publication
def test_get_publication():
    save_publications([sample_paper])

    paper = get_publication("12345")

    assert paper is not None
    assert paper.title == "MRI Research"


# Test retrieving a nonexistent publication
def test_get_missing_publication():
    assert get_publication("99999") is None


# Test retrieving all publications
def test_get_publications():
    save_publications([sample_paper])

    papers = get_publications()

    assert len(papers) == 1
    assert papers[0].pmid == "12345"


# Test saving publication embeddings
def test_save_embedding():
    save_publications([sample_paper])

    embedding = [1.0] + [0.0] * 383
    save_embedding("12345", embedding)

    paper = get_publication("12345")

    assert paper.embedding is not None
    assert len(paper.embedding) == 384
    assert paper.embedding[0] == 1.0


# Test retrieving publications without embeddings
def test_get_unembedded_publications():
    save_publications([sample_paper])

    papers = get_unembedded_publications()
    assert len(papers) == 1

    save_embedding("12345", [1.0] + [0.0] * 383)

    assert len(get_unembedded_publications()) == 0


# Test semantic search ranking and cosine distance
def test_semantic_search():
    second_paper = {**sample_paper, "pmid": "67890"}

    save_publications([sample_paper, second_paper])

    # Create synthetic embeddings
    first_embedding = [1.0, 0.0] + [0.0] * 382
    second_embedding = [0.0, 1.0] + [0.0] * 382

    save_embedding("12345", first_embedding)
    save_embedding("67890", second_embedding)

    results = semantic_search(first_embedding, 2)

    # Verify ranking and distances
    assert len(results) == 2
    assert results[0][0].pmid == "12345"
    assert results[1][0].pmid == "67890"
    assert results[0][1] == pytest.approx(0.0)
    assert results[1][1] == pytest.approx(1.0)