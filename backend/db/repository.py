from sqlalchemy.dialects.postgresql import insert
from db.database import SessionLocal
from db.models import Publication
from sqlalchemy import select

# Save or update publications
def save_publications(papers):
    if not papers:
        return

    with SessionLocal() as session:
        statement = insert(Publication).values(papers)

        statement = statement.on_conflict_do_update(
            index_elements=["pmid"],
            set_={
                column.name: statement.excluded[column.name]
                for column in Publication.__table__.columns
                if column.name not in ("pmid", "embedding")
            }
        )

        session.execute(statement)
        session.commit()


# Retrieve a publication by PMID
def get_publication(pmid: str):
    with SessionLocal() as session:
        return session.get(Publication, pmid)


# Retrieve all publications
def get_publications():
    with SessionLocal() as session:
        statement = select(Publication)
        return session.scalars(statement).all()


# Retrieve publications without embeddings
def get_unembedded_publications():
    with SessionLocal() as session:
        statement = select(Publication).where(
            Publication.embedding.is_(None)
        )
        return session.scalars(statement).all()


# Save a publication embedding
def save_embedding(pmid: str, embedding: list[float]):
    with SessionLocal() as session:
        paper = session.get(Publication, pmid)

        if paper is not None:
            paper.embedding = embedding
            session.commit()
            

def semantic_search(query_embedding: list[float], limit: int = 10):
    with SessionLocal() as session:
        distance = Publication.embedding.cosine_distance(query_embedding)

        statement = (
            select(Publication, distance.label("distance"))
            .where(Publication.embedding.is_not(None))
            .order_by(distance)
            .limit(limit)
        )

        return session.execute(statement).all()

    
if __name__ == "__main__":
    papers = get_publications()

    print(f"Total publications: {len(papers)}")

    for paper in papers:
        print(paper.pmid, paper.title)