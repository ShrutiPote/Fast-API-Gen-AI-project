
from sqlalchemy.orm import Session

from services.full_text_serach_service import full_text_search
from services.retrieval_service import retrieve_relevant_chunks


def hybrid_search(
    db: Session,
    question: str,
    top_k: int = 5,
    candidate_k: int = 10,
    rrf_k: int = 60
):
    # 1. Full-text search
    keyword_results = full_text_search(
        db=db,
        question=question,
        top_k=candidate_k
    )

    # 2. Vector search
    vector_results = retrieve_relevant_chunks(
        db=db,
        question=question,
        top_k=candidate_k
    )

    # 3. Combine rankings using RRF
    scores = {}
    chunks = {}

    # Process keyword results
    for rank, result in enumerate(keyword_results, start=1):

        chunk = result[0]
        chunk_id = chunk.id

        chunks[chunk_id] = chunk

        scores[chunk_id] = scores.get(chunk_id, 0) + (
            1 / (rrf_k + rank)
        )

    # Process vector results
    for rank, result in enumerate(vector_results, start=1):

        chunk = result[0]
        chunk_id = chunk.id

        chunks[chunk_id] = chunk

        scores[chunk_id] = scores.get(chunk_id, 0) + (
            1 / (rrf_k + rank)
        )

    # 4. Sort by combined RRF score
    ranked_chunks = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    # 5. Return top results
    return [
        {
            "chunk": chunks[chunk_id],
            "rrf_score": score
        }
        for chunk_id, score in ranked_chunks[:top_k]
    ]
