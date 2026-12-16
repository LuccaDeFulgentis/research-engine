from logging.config import fileConfig
from db.database import Base, engine
import db.models as models
from alembic import context


# Initialize Alembic configuration
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


# Exclude tables managed by LangGraph
def include_name(name, type_, parent_names):
    if type_ == "table":
        return name not in {
            "checkpoints",
            "checkpoint_blobs",
            "checkpoint_writes",
            "checkpoint_migrations"
        }

    return True


# Run migrations without a database connection
def run_migrations_offline() -> None:
    url = engine.url

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# Run migrations with a database connection
def run_migrations_online() -> None:
    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_name=include_name
        )

        with context.begin_transaction():
            context.run_migrations()


# Execute migrations
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()