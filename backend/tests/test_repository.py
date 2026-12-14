import pytest
from unittest.mock import patch
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from database import Base, DATABASE_URL
from models import Publication
from repository import save_publications, get_publication, get_publications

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

    with patch("repository.SessionLocal", TestSession):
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