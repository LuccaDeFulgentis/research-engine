# Format retrieved publications for the LLM
def build_context(results):
    sections = []

    for paper, score in results:
        sections.append(
            f"PMID: {paper.pmid}\n"
            f"Title: {paper.title}\n"
            f"Year: {paper.year}\n"
            f"Journal: {paper.journal}\n"
            f"Abstract: {paper.abstract}"
        )

    return "\n\n---\n\n".join(sections)


if __name__ == "__main__":
    from retrieval.reranker import search_reranked

    results = search_reranked(
        "MRI biomarkers for Alzheimer's disease progression",
        limit=5
    )

    print(build_context(results))