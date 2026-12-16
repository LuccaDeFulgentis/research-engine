from uuid import uuid4
from langgraph.checkpoint.postgres import PostgresSaver
from agents.checkpoint import get_connection_string
from agents.graph import build_graph


# Assign a unique workflow identifier
thread_id = str(uuid4())

config = {
    "configurable": {
        "thread_id": thread_id
    }
}

print("Thread ID:", thread_id)


# Execute and interrupt the workflow
with PostgresSaver.from_conn_string(
    get_connection_string()
) as checkpointer:

    graph = build_graph(
        checkpointer,
        interrupt_before=["generate"]
    )

    graph.invoke({
        "query": "What MRI biomarkers predict Alzheimer's disease progression?",
        "limit": 5,
        "attempts": 0,
        "retrieval_attempts": 0,
        "errors": []
    }, config=config)

    snapshot = graph.get_state(config)

    print("\nWorkflow interrupted")
    print("Next nodes:", snapshot.next)
    print("Retrieval attempts:", snapshot.values["retrieval_attempts"])

    assert snapshot.next == ("generate",)


# Reconnect to PostgreSQL and resume the workflow
with PostgresSaver.from_conn_string(
    get_connection_string()
) as checkpointer:

    graph = build_graph(checkpointer)

    print("\nResuming workflow...")

    result = graph.invoke(None, config=config)

    print("Status:", result["status"])
    print("Retrieval attempts:", result["retrieval_attempts"])
    print("Generation attempts:", result["attempts"])

    assert result["status"] == "completed"
    assert result["retrieval_attempts"] == snapshot.values["retrieval_attempts"]

    print("Recovery test passed.")