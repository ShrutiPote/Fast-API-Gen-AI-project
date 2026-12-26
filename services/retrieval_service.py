from sqlalchemy import select
from sqlalchemy.orm import Session
from common_models.models import DocumentChunk
from services.embedding_service import generate_embedding


def retrieve_relevant_chunks(
    db: Session,
    question: str,
    top_k: int = 3,
    max_distance: float = 0.5
):
    query_embedding = generate_embedding(question)

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(DocumentChunk, distance.label("distance"))
        .where(distance <= max_distance)
        .order_by(distance)
        .limit(top_k)
    )

    results = db.execute(statement).all()

    # Print actual cosine distances
    # for chunk, dist in results:
        # print("Document ID:", chunk.id)
        # print("Document Content:", chunk.content)
        # print("Cosine Distance:", dist)

    return results