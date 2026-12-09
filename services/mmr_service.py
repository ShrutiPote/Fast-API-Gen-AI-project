
import math


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity between two vectors."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def mmr_selection(
    ranked_results: list,
    top_k: int = 5,
    lambda_mult: float = 0.7
):
    if not 0 <= lambda_mult <= 1:
        raise ValueError("lambda_mult must be between 0 and 1")

    if not ranked_results or top_k <= 0:
        return []

    # Normalize cross-encoder relevance scores to 0–1
    scores = [item["rerank_score"] for item in ranked_results]

    min_score = min(scores)
    max_score = max(scores)

    if max_score == min_score:
        relevance_scores = [1.0] * len(scores)
    else:
        relevance_scores = [
            (score - min_score) / (max_score - min_score)
            for score in scores
        ]

    selected = []
    remaining = list(range(len(ranked_results)))

    while remaining and len(selected) < top_k:

        best_index = None
        best_mmr_score = float("-inf")

        for index in remaining:

            candidate = ranked_results[index]
            candidate_embedding = candidate["chunk"].embedding

            # Calculate maximum similarity to selected chunks
            max_redundancy = 0.0

            if selected:
                max_redundancy = max(
                    max(
                        0.0,
                        cosine_similarity(
                            candidate_embedding,
                            ranked_results[selected_index]["chunk"].embedding
                        )
                    )
                    for selected_index in selected
                )

            mmr_score = (
                lambda_mult * relevance_scores[index]
                - (1 - lambda_mult) * max_redundancy
            )

            if mmr_score > best_mmr_score:
                best_mmr_score = mmr_score
                best_index = index

        selected.append(best_index)
        remaining.remove(best_index)

    return [ranked_results[index] for index in selected]
