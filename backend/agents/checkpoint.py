from db.database import engine
from langgraph.checkpoint.postgres import PostgresSaver


# Construct PostgreSQL connection string
def get_connection_string():
    return engine.url.set(
        drivername="postgresql"
    ).render_as_string(hide_password=False)


# Initialize checkpoint tables
def setup_checkpoints():
    with PostgresSaver.from_conn_string(
        get_connection_string()
    ) as checkpointer:
        checkpointer.setup()


if __name__ == "__main__":
    setup_checkpoints()
    print("Checkpoint tables initialized.")