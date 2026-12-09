from sqlalchemy.orm import Session

from services.hybrid_search_service import hybrid_search
from services.mmr_service import mmr_selection
from services.multi_query_retrieval_service import multi_query_retrieval
from services.retrieval_service import retrieve_relevant_chunks
from services.llm_service import generate_response
from services.reranking_service import rerank_chunks

RAG_SYSTEM_PROMPT = """
You are an employee information assistant.

Instructions:
1. Answer using only the provided context.
2. Do not invent employee information.
3. If the answer is not available in the context,
   clearly say that the information is not available.
4. Keep answers clear and structured.
"""


async def generate_rag_response(db: Session, question: str):

    # 1. Retrieve relevant chunks
    # results = retrieve_relevant_chunks(
    #     db=db,
    #     question=question,
    #     top_k=3,
    #     max_distance=0.5
    # )

    results = hybrid_search(
        db=db,
        question=question,
        top_k=5,
        candidate_k=10
    )

    if not results:
        return {
            "answer": "Information is not available in the documents.",
            "sources": []
        }

    context_parts = []
    sources = []

    for item in results:
        chunk = item["chunk"]

        context_parts.append(
            f"Source: {chunk.source_name}\n"
            f"Chunk: {chunk.chunk_index}\n"
            f"Content: {chunk.content}"
        )

        sources.append({
            "document": chunk.source_name,
            "chunk_index": chunk.chunk_index,
            "rrf_score": float(item["rrf_score"])
        })

    context = "\n\n".join(context_parts)

    prompt = f"""
    Reference context:
    {context}

    Question:
    {question}
    """

    answer = await generate_response(
        prompt=prompt,
        system_prompt=RAG_SYSTEM_PROMPT
    )

    return {
        "answer": answer,
        "sources": sources
    }


#after reranking
async def generate_hybrid_rag_response(db: Session, question: str):

    # Step 1: Retrieve candidate chunks using hybrid search
    # results = hybrid_search(
    #     db=db,
    #     question=question,
    #     top_k=10,
    #     candidate_k=20
    # )

    #Make use of multi-query retrieval to get more relevant chunks
    results = await multi_query_retrieval(
        db=db,
        question=question
    )

    if not results:
        return {
            "answer": "I couldn't find relevant information.",
            "sources": []
        }

    print("\n===== RETRIEVED CHUNKS =====")

    for item in results:
        chunk = item["chunk"]

        print({
            "source": chunk.source_name,
            "chunk_id": chunk.id,
            "content": chunk.content[:200]
        })

    # Step 2: Rerank retrieved chunks
    ranked_results = rerank_chunks(
        question=question,
        chunks=results,
        top_k=3
    )

    if not ranked_results:
        return {
            "answer": "I couldn't find relevant information.",
            "sources": []
        }

    # Step 3: Select relevant and diverse chunks using MMR
    selected_chunks = mmr_selection(
        ranked_results=ranked_results,
        top_k=5,
        lambda_mult=0.7
    )
    # print("\n===== RERANKED CHUNKS =====")

    # for item in ranked_results:
    #     chunk = item["chunk"]

    #     print({
    #         "source": chunk.source_name,
    #         "rerank_score": item["rerank_score"],
    #         "content": chunk.content[:200]
    #     })

    # # Step 3: Prepare context and source information
    # context_parts = []
    # sources = []

    # for item in ranked_results:
    #     chunk = item["chunk"]

    #     context_parts.append(
    #         f"Source: {chunk.source_name}\n"
    #         f"Chunk: {chunk.chunk_index}\n"
    #         f"Content: {chunk.content}"
    #     )

    #     sources.append({
    #         "document": chunk.source_name,
    #         "chunk_index": chunk.chunk_index,
    #         "rrf_score": item["rrf_score"],
    #         "rerank_score": item["rerank_score"]
    #     })

    # context = "\n\n".join(context_parts)
     # Step 4: Prepare context
    context = "\n\n".join(
        item["chunk"].content
        for item in selected_chunks
    )

    # Step 4: Generate final answer
    prompt = f"""
    Reference context:
    {context}

    Question:
    {question}
    """

    # Step 6: Return answer and sources
    sources = [
        {
            "source": item["chunk"].source_name,
            "chunk_index": item["chunk"].chunk_index,
            "rerank_score": item["rerank_score"]
        }
        for item in selected_chunks
    ]

    answer = await generate_response(
        prompt=prompt,
        system_prompt=RAG_SYSTEM_PROMPT
    )

    return {
        "answer": answer,
        "sources": sources
    }