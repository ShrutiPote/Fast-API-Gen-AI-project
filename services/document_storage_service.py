from sqlalchemy.orm import Session

from common_models.models import DocumentChunk
from services.embedding_service import generate_embedding


def store_document_chunks(
    db: Session,
    source_name: str,
    chunks: list[str]
):
    documents = []

    for index, chunk in enumerate(chunks):

        embedding = generate_embedding(chunk)
        print("embedding",embedding)

        document = DocumentChunk(
            source_name=source_name,
            chunk_index=index,
            content=chunk,
            embedding=embedding
        )

        documents.append(document)

    print("documnets",documents)

    try:
        db.add_all(documents)
        db.commit()

        for document in documents:
            db.refresh(document)

        return documents

    except Exception:
        db.rollback()
        raise