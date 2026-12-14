from sqlalchemy.dialects.postgresql import insert
from database import SessionLocal
from models import Publication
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
                if column.name != "pmid"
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

if __name__ == "__main__":
    papers = get_publications()

    print(f"Total publications: {len(papers)}")

    for paper in papers:
        print(paper.pmid, paper.title)