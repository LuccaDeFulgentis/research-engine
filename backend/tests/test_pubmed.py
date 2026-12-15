from unittest.mock import patch
from ingestion.pubmed import (
    search_papers,
    fetch_papers,
    normalize_papers,
    search_literature,
    clean_text
)

# Sample publication data
sample_papers = {
    "PubmedArticle": [
        {
            "MedlineCitation": {
                "PMID": "12345",
                "Article": {
                    "ArticleTitle": "Alzheimer MRI",
                    "Abstract": {
                        "AbstractText": ["Sample abstract."]
                    },
                    "Journal": {
                        "Title": "Medical Journal",
                        "JournalIssue": {
                            "PubDate": {"Year": "2026"}
                        }
                    },
                    "AuthorList": [
                        {
                            "ForeName": "John",
                            "LastName": "Smith"
                        }
                    ]
                }
            }
        }
    ]
}


# Test searching for paper IDs
def test_search_papers():
    with patch("ingestion.pubmed.Entrez.esearch"):
        with patch("ingestion.pubmed.Entrez.read") as mock_read:
            mock_read.return_value = {"IdList": ["12345"]}

            assert search_papers("MRI", 1) == ["12345"]


# Test fetching publication data
def test_fetch_papers():
    with patch("ingestion.pubmed.Entrez.efetch"):
        with patch("ingestion.pubmed.Entrez.read") as mock_read:
            mock_read.return_value = sample_papers

            assert fetch_papers(["12345"]) == sample_papers


# Test fetching with no IDs
def test_fetch_empty_papers():
    with patch("ingestion.pubmed.Entrez.efetch") as mock_fetch:
        assert fetch_papers([]) == {"PubmedArticle": []}
        mock_fetch.assert_not_called()


# Test normalizing publication data
def test_normalize_papers():
    results = normalize_papers(sample_papers)

    assert len(results) == 1
    assert results[0]["pmid"] == "12345"
    assert results[0]["title"] == "Alzheimer MRI"
    assert results[0]["abstract"] == "Sample abstract."
    assert results[0]["authors"] == ["John Smith"]
    assert results[0]["journal"] == "Medical Journal"
    assert results[0]["year"] == 2026
    assert results[0]["doi"] is None
    assert results[0]["url"] == "https://pubmed.ncbi.nlm.nih.gov/12345/"


# Test normalizing an empty response
def test_normalize_empty_papers():
    assert normalize_papers({"PubmedArticle": []}) == []


# Test the entire pipeline
def test_search_literature():
    with patch("ingestion.pubmed.Entrez.esearch"):
        with patch("ingestion.pubmed.Entrez.efetch"):
            with patch("ingestion.pubmed.Entrez.read") as mock_read:
                mock_read.side_effect = [
                    {"IdList": ["12345"]},
                    sample_papers
                ]

                results = search_literature("MRI", 1)

                assert len(results) == 1
                assert results[0]["pmid"] == "12345"


# Test HTML removal
def test_clean_text():
    assert clean_text("<i>VEGFA</i>") == "VEGFA"
    assert clean_text("p < 0.05 and x > 10") == "p < 0.05 and x > 10"
    assert clean_text("A &amp; B") == "A & B"