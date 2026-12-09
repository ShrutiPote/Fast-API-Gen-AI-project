from services.multi_query_service import generate_multiple_queries
from services.hybrid_search_service import hybrid_search


async def multi_query_retrieval(db, question: str):

    # Step 1: Generate alternative queries
    queries = await generate_multiple_queries(question)

    # Include original question
    all_queries = [question] + queries

    unique_chunks = {}

    # Step 2: Search using each query
    for query in all_queries:

        results = hybrid_search(
            db=db,
            question=query,
            top_k=10,
            candidate_k=20
        )

        # Step 3: Remove duplicate chunks
        for item in results:

            chunk = item["chunk"]

            if chunk.id not in unique_chunks:
                unique_chunks[chunk.id] = item

            else:
                # Keep the highest RRF score
                if item["rrf_score"] > unique_chunks[chunk.id]["rrf_score"]:
                    unique_chunks[chunk.id] = item

    # Step 4: Return unique chunks
    return list(unique_chunks.values())