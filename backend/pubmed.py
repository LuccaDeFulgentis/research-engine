import os
from Bio import Entrez
from dotenv import load_dotenv
from pprint import pprint
import re
import html

# Load environment variables
load_dotenv()
Entrez.email = os.getenv("NCBI_EMAIL")


# Remove HTML tags and decode HTML entities
def clean_text(text: str) -> str:
    text = re.sub(r"</?[a-zA-Z][a-zA-Z0-9]*\b[^>]*>", "", text)
    text = html.unescape(text)
    return text.strip()


# Search PubMed for limit (int) amount of papers related to query (string).
def search_papers(query: str, limit: int = 10):

    with Entrez.esearch(
        db="pubmed",
        term=query,
        retmax=limit
    ) as handle:
        results = Entrez.read(handle)

    return results["IdList"]


# Fetch publication records using their IDs
def fetch_papers(paper_ids):

    if not paper_ids:
        return {"PubmedArticle": []}

    with Entrez.efetch(
        db="pubmed",
        id=",".join(paper_ids),
        retmode="xml"
    ) as handle:
        papers = Entrez.read(handle)

    return papers


# Extract and normalize publication metadata
def normalize_papers(papers):

    processed_papers = []

    for paper in papers["PubmedArticle"]:

        citation = paper["MedlineCitation"]
        article = citation["Article"]

        # Extract publication ID and title
        pmid = str(citation["PMID"])
        title = clean_text(str(article["ArticleTitle"]))

        # Extract abstract
        abstract = article.get("Abstract", {}).get("AbstractText", [])
        abstract_text = clean_text(" ".join(abstract))

        # Extract journal
        journal = str(article["Journal"]["Title"])

        # Extract publication year
        pub_date = article["Journal"]["JournalIssue"]["PubDate"]
        year = int(pub_date["Year"]) if pub_date.get("Year") else None

        # Extract authors
        authors = []

        for author in article.get("AuthorList", []):
            first_name = author.get("ForeName", "")
            last_name = author.get("LastName", "")

            name = f"{first_name} {last_name}".strip()

            if name:
                authors.append(name)
            elif author.get("CollectiveName"):
                authors.append(str(author["CollectiveName"]))

        # Extract DOI
        doi = None

        for identifier in paper.get("PubmedData", {}).get("ArticleIdList", []):
            if identifier.attributes.get("IdType") == "doi":
                doi = str(identifier)
                break

        # Create standardized publication dictionary
        paper_data = {
            "pmid": pmid,
            "title": title,
            "abstract": abstract_text,
            "authors": authors,
            "journal": journal,
            "year": year,
            "doi": doi,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        }

        processed_papers.append(paper_data)

    return processed_papers


# Execute the literature retrieval pipeline
def search_literature(query: str, limit: int = 10):

    paper_ids = search_papers(query, limit)
    papers = fetch_papers(paper_ids)
    processed_papers = normalize_papers(papers)

    return processed_papers


#Unit Tests
if __name__ == "__main__":

    results = search_literature("Alzheimer MRI", 10)

    print("Total papers:", len(results))

    if results:
        pprint(results[0])