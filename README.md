# FastAPI GenAI – Employee Skill Matching & RAG Assistant

An AI-powered employee skill-matching assistant built using FastAPI, PostgreSQL, pgvector, Ollama, and Retrieval-Augmented Generation (RAG).

The application retrieves relevant employee information based on user queries and generates context-aware responses using locally hosted Large Language Models (LLMs).

## 🚀 Project Overview

This project demonstrates the integration of modern backend technologies with Generative AI and RAG architecture.

It allows users to:
- Store employee information and technical skills.
- Generate embeddings from employee documents.
- Perform semantic search using vector embeddings.
- Retrieve relevant information using hybrid search.
- Improve retrieval quality through reranking.
- Generate responses using locally hosted LLMs.
- Evaluate RAG performance.

## 🛠️ Tech Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic

### Database
- PostgreSQL
- pgvector
- Alembic

### Generative AI
- Ollama
- Llama 3.2
- Nomic Embed Text
- LangChain

### RAG Implementation
- Document Chunking
- Text Embeddings
- Semantic Search
- Vector Search
- Full-Text Search
- Hybrid Retrieval
- Reciprocal Rank Fusion (RRF)
- Reranking
- Multi-Query Retrieval
- RAG Evaluation using RAGAS

## 🧠 RAG Architecture

The application follows a Retrieval-Augmented Generation pipeline.

1. **Document Ingestion:** Employee resumes and documents are loaded into the application.
2. **Chunking:** Documents are divided into smaller chunks.
3. **Embedding Generation:** Text chunks are converted into vector embeddings using Nomic Embed Text through Ollama.
4. **Vector Storage:** Embeddings are stored in PostgreSQL using pgvector.
5. **Retrieval:** Relevant chunks are retrieved using semantic and full-text search.
6. **Hybrid Search:** Vector and keyword search results are combined using Reciprocal Rank Fusion.
7. **Reranking:** Retrieved documents are reranked to improve relevance.
8. **Response Generation:** Llama 3.2 generates responses using the retrieved context.

## 🤖 Models Used

| Model | Purpose |
|---|---|
| Llama 3.2 | LLM response generation |
| Nomic Embed Text | Text embedding generation |

Models are served locally using Ollama.

## 🗄️ Database

PostgreSQL is used for structured employee data and document storage.

pgvector enables similarity search over stored embeddings.

Alembic is used to manage database schema migrations.

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure your PostgreSQL database connection and Ollama URL.

### 5. Install and configure Ollama

Download Ollama from https://ollama.com/

Pull the required models:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

Ensure the Ollama service is running.

### 6. Run database migrations

```bash
alembic upgrade head
```

### 7. Start FastAPI

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## 📌 Key Learning Outcomes

- Building REST APIs using FastAPI.
- Database integration using SQLAlchemy and PostgreSQL.
- Managing database migrations using Alembic.
- Implementing vector databases with pgvector.
- Understanding embeddings and semantic similarity.
- Building advanced RAG pipelines.
- Implementing hybrid retrieval and reranking.
- Integrating locally hosted LLMs using Ollama.
- Evaluating RAG responses using RAGAS.

## 🔮 Future Enhancements

- LangGraph-based agent workflows.
- Advanced retrieval strategies.
- Improved response evaluation.
- Authentication and authorization.
- Docker-based deployment.

## 👨‍💻 Author

**Your Name**

Python Backend Developer | FastAPI | Django | Generative AI | RAG

