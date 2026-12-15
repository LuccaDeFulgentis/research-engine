from retrieval.reranker import search_reranked
from generation.context import build_context
from generation.prompts import SYSTEM_PROMPT, build_prompt
from generation.llm import generate_response
from generation.schemas import ResearchReport
from generation.validation import validate_report


# Retrieve publications and generate a research report
def generate_report(query: str, limit: int = 5):
    results = search_reranked(query, limit)

    if not results:
        return ResearchReport(
            summary="No publications found.",
            findings=[],
            limitations=[],
            conflicting_evidence=[]
        )

    # Construct research context
    context = build_context(results)
    prompt = build_prompt(query, context)

    # Generate structured report
    report = generate_response(
        prompt,
        system_prompt=SYSTEM_PROMPT,
        schema=ResearchReport
    )

    # Validate research report
    errors = validate_report(report, results, query)

    if errors:
        raise ValueError(f"Report validation failed: {errors}")

    return report


if __name__ == "__main__":
    report = generate_report(
        "What MRI biomarkers predict Alzheimer's disease progression?"
    )

    print(report.model_dump_json(indent=2))