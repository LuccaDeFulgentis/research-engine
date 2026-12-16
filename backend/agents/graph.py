import json
from uuid import uuid4
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver
from agents.checkpoint import get_connection_string
from agents.state import ResearchState
from agents.nodes import (
    retrieve_node,
    assess_node,
    reformulate_node,
    generate_node,
    validate_node
)


MAX_ATTEMPTS = 3
MAX_RETRIEVAL_ATTEMPTS = 3


# Route after evidence assessment
def route_assessment(state: ResearchState):
    if state["evidence_sufficient"]:
        return "generate"

    if state["retrieval_attempts"] >= MAX_RETRIEVAL_ATTEMPTS:
        return "insufficient"

    return "reformulate"


# Route after validation
def route_validation(state: ResearchState):
    if state["status"] == "completed":
        return END

    if state["attempts"] >= MAX_ATTEMPTS:
        return "fail"

    return "generate"


# Handle insufficient evidence
def insufficient_node(state: ResearchState):
    return {
        "status": "insufficient_evidence",
        "report": None,
        "errors": [state["evidence_feedback"]]
    }


# Handle exhausted generation retries
def fail_node(state: ResearchState):
    return {
        "status": "failed",
        "report": None
    }


# Construct research workflow
def build_graph(checkpointer=None, interrupt_before=None):
    graph = StateGraph(ResearchState)

    # Register nodes
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("assess", assess_node)
    graph.add_node("reformulate", reformulate_node)
    graph.add_node("generate", generate_node)
    graph.add_node("validate", validate_node)
    graph.add_node("insufficient", insufficient_node)
    graph.add_node("fail", fail_node)

    # Connect retrieval nodes
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "assess")
    graph.add_conditional_edges("assess", route_assessment)
    graph.add_edge("reformulate", "retrieve")

    # Connect generation nodes
    graph.add_edge("generate", "validate")
    graph.add_conditional_edges("validate", route_validation)

    # Connect terminal nodes
    graph.add_edge("insufficient", END)
    graph.add_edge("fail", END)

    return graph.compile(
    checkpointer=checkpointer,
    interrupt_before=interrupt_before
)


# Initialize graph without persistence for regression testing
research_graph = build_graph()


if __name__ == "__main__":

    # Assign a unique identifier to the workflow
    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    print("Thread ID:", thread_id)

    # Execute workflow with PostgreSQL checkpointing
    with PostgresSaver.from_conn_string(
        get_connection_string()
    ) as checkpointer:

        graph = build_graph(checkpointer)

        result = graph.invoke({
            "query": "What MRI biomarkers predict Alzheimer's disease progression?",
            "limit": 5,
            "attempts": 0,
            "retrieval_attempts": 0,
            "errors": []
        }, config=config)

        print("Status:", result["status"])
        print("Retrieval attempts:", result["retrieval_attempts"])
        print("Generation attempts:", result["attempts"])
        print("Evidence feedback:", result.get("evidence_feedback"))
        print("Errors:", result["errors"])

        if result.get("report"):
            print(json.dumps(result["report"], indent=2))