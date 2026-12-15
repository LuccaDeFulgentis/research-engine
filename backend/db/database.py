import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine, URL, text


load_dotenv()

# Database connection configuration
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    database=os.getenv("POSTGRES_DB")
)

# Create database engine
engine = create_engine(DATABASE_URL)

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Base class for database models
class Base(DeclarativeBase):
    pass

# Test database connection
if __name__ == "__main__":
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print(result.scalar())