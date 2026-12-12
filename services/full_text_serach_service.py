from sqlalchemy import select, func
from sqlalchemy.orm import Session
from common_models.models import DocumentChunk


def full_text_search(
    db: Session,
    question: str,
    top_k: int = 5
):
    search_query = func.plainto_tsquery("english", question)

    rank = func.ts_rank(
        DocumentChunk.search_vector,
        search_query
    )

    statement = (
        select(DocumentChunk, rank.label("rank"))
        .where(DocumentChunk.search_vector.op("@@")(search_query))
        .order_by(rank.desc())
        .limit(top_k)
    )

    results = db.execute(statement).all()

    return results