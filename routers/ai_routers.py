
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from doc_services.doc_services import load_document, split_into_chunks
from services.full_text_serach_service import full_text_search
from services.hybrid_search_service import hybrid_search
from services.llm_service import generate_response
from services.rag_service import generate_hybrid_rag_response, generate_rag_response

router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)

# import ollama

# response = ollama.embed(
#     model='nomic-embed-text',
#     input='The sky is blue because of Rayleigh scattering',
# )
# embeddings = response["embeddings"]

# print(type(embeddings))
# print("Embedding dimensions:", len(embeddings[0]))


class PromptRequest(BaseModel):
    prompt: str


@router.post("/ask")
async def ask_ai(request: PromptRequest):

    system_prompt = """
    You are a helpful Python backend assistant.

    Rules:
    1. Explain concepts in simple language.
    2. Provide practical Python examples.
    3. Keep answers structured and concise.
    """

    try:
        answer = await generate_response(
            prompt=request.prompt,
            system_prompt=system_prompt
        )

        return {
            "success": True,
            "question": request.prompt,
            "answer": answer
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate AI response"
        )


from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from services.document_storage_service import store_document_chunks


@router.post("/documents/upload")
def upload_document(
    file_name: str,
    db: Session = Depends(get_db)
):
    file_path = f"documents/{file_name}"

    try:
        content = load_document(file_path)

        chunks = split_into_chunks(
            content,
            chunk_size=100,
            overlap=20
        )

        documents = store_document_chunks(
            db=db,
            source_name=file_name,
            chunks=chunks
        )

        return {
            "success": True,
            "file_name": file_name,
            "total_chunks": len(documents),
            "message": "Document embeddings stored successfully"
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from services.retrieval_service import retrieve_relevant_chunks


@router.post("/search")
def search_documents(
    question: str,
    db: Session = Depends(get_db)
):
    results = retrieve_relevant_chunks(
        db=db,
        question=question,
        top_k=3
    )

    return {
        "results": [
            {
                "content": item.content,
                "source": item.source_name,
                "chunk_index": item.chunk_index
            }
            for item in results
        ]
    }

@router.post("/ask-rag")
async def ask_rag(
    request: PromptRequest,
    db: Session = Depends(get_db)
):
    try:
        result = await generate_rag_response(
            db=db,
            question=request.prompt
        )

        return {
            "success": True,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate RAG response"
        )

@router.post("/full-text-search")
def test_full_text_search(
    question: str,
    db: Session = Depends(get_db)
):
    results = full_text_search(
        db=db,
        question=question,
        top_k=5
    )

    return {
        "results": [
            {
                "content": chunk.content,
                "rank": float(rank)
            }
            for chunk, rank in results
        ]
    }

@router.post("/hybrid-search")
def search_hybrid(
    question: str,
    db: Session = Depends(get_db)
):
    results = hybrid_search(
        db=db,
        question=question,
        top_k=5,
        candidate_k=10
    )

    return {
        "results": [
            {
                "content": item["chunk"].content,
                "source": item["chunk"].source_name,
                "chunk_index": item["chunk"].chunk_index,
                "rrf_score": item["rrf_score"]
            }
            for item in results
        ]
    }



@router.post("/ask-hybrid-rag")
async def ask_hybrid_rag(
    request: PromptRequest,
    db: Session = Depends(get_db)
):
    result = await generate_hybrid_rag_response(
        db=db,
        question=request.prompt
    )

    return {
        "success": True,
        "question": request.prompt,
        "answer": result["answer"],
        "sources": result["sources"]
    }