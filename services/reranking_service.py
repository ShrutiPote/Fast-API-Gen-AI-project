from sentence_transformers import CrossEncoder

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

reranker = CrossEncoder(RERANKER_MODEL)


def rerank_chunks(question: str, chunks: list, top_k: int = 3):
    pairs = []

    for item in chunks:
        chunk = item["chunk"]

        pairs.append([
            question,
            chunk.content
        ])

    scores = reranker.predict(pairs)

    ranked_results = []

    for item, score in zip(chunks, scores):
        ranked_results.append({
            "chunk": item["chunk"],
            "rrf_score": item["rrf_score"],
            "rerank_score": float(score)
        })

    ranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked_results[:top_k]