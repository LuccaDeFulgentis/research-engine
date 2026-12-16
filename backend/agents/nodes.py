from agents.state import ResearchState
from retrieval.reranker import search_reranked
from generation.context import build_context
from generation.prompts import SYSTEM_PROMPT, build_prompt
from generation.llm import generate_response
from generation.schemas import ResearchReport, EvidenceAssessment, SearchQuery
from generation.validation import validate_report
from pydantic import ValidationError


# Retrieve relevant publications
def retrieve_node(state: ResearchState):
    query = state.get("search_query", state["query"])
    results = search_reranked(query, state["limit"])

    print(f"\nSearch query: {query}")

    # Convert publications into serializable dictionaries
    publications = []

    for paper, score in results:
        print(f"{score:.4f} | {paper.title}")

        publications.append({
            "pmid": str(paper.pmid),
            "title": paper.title,
            "abstract": paper.abstract,
            "year": paper.year,
            "journal": paper.journal,
            "score": float(score)
        })

    return {
        "results": publications,
        "context": build_context(results),
        "retrieval_attempts": state.get("retrieval_attempts", 0) + 1,
        "status": "retrieved" if results else "no_results"
    }


# Assess whether publications provide sufficient evidence
def assess_node(state: ResearchState):
    if not state["results"]:
        return {
            "evidence_sufficient": False,
            "evidence_feedback": "No publications found."
        }

    prompt = f"""
Research question:
{state["query"]}

Retrieved publications:
{state["context"]}

Determine whether the publications contain relevant evidence
that can answer at least part of the research question.

Rules:
- Evidence does not need to be comprehensive.
- Partial but relevant evidence is sufficient.
- Missing details can be discussed as limitations.
- Return false only if the publications contain no meaningful
  evidence relevant to the research question.
- Provide a complete, concise explanation.
"""

    assessment = generate_response(
        prompt,
        system_prompt="Assess scientific evidence relevance and sufficiency.",
        schema=EvidenceAssessment
    )

    print(f"Evidence sufficient: {assessment.sufficient}")
    print(f"Evidence feedback: {assessment.reasoning}")

    return {
        "evidence_sufficient": assessment.sufficient,
        "evidence_feedback": assessment.reasoning
    }


# Reformulate the search query
def reformulate_node(state: ResearchState):
    prompt = f"""
Original research question:
{state["query"]}

Previous search query:
{state.get("search_query", state["query"])}

Evidence feedback:
{state["evidence_feedback"]}

Generate a concise alternative search query that addresses
the missing evidence. Preserve the original research intent.
"""

    response = generate_response(
        prompt,
        system_prompt="Generate effective biomedical literature search queries.",
        schema=SearchQuery
    )

    print(f"Reformulated query: {response.query}")

    return {
        "search_query": response.query
    }


# Generate a structured research report
def generate_node(state: ResearchState):
    prompt = build_prompt(state["query"], state["context"])
    attempts = state.get("attempts", 0) + 1

    # Include feedback from previous attempts
    if state.get("errors"):
        feedback = "\n".join(state["errors"])
        prompt += f"\n\nCorrect these previous errors:\n{feedback}"

    try:
        report = generate_response(
            prompt,
            system_prompt=SYSTEM_PROMPT,
            schema=ResearchReport
        )
    except ValidationError as error:
        return {
            "report": None,
            "errors": [str(error)],
            "attempts": attempts,
            "status": "invalid"
        }

    return {
        "report": report.model_dump(mode="json"),
        "attempts": attempts,
        "errors": [],
        "status": "generated"
    }


# Validate the generated report
def validate_node(state: ResearchState):
    if state.get("report") is None:
        return {"status": "invalid"}

    report = ResearchReport.model_validate(state["report"])

    errors = validate_report(
        report,
        state["results"],
        state["query"]
    )

    return {
        "errors": errors,
        "status": "invalid" if errors else "completed"
    }