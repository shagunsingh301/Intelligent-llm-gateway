from fastapi import FastAPI
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
import uuid

app = FastAPI()

# Load embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to Qdrant
client = QdrantClient(":memory:")

# Create collection
client.create_collection(
    collection_name="semantic_cache",
    vectors_config=models.VectorParams(
        size=384,
        distance=models.Distance.COSINE
    )
)

SIMILARITY_THRESHOLD = 0.80


class QueryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)


class QueryResponse(BaseModel):
    query: str
    answer: str
    model: str
    status: str
    cache_hit: bool


@app.get("/")
def home():
    return {"message": "Intelligent LLM Gateway is running!"}


@app.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest):

    # Generate embedding
    vector = embedding_model.encode(request.query).tolist()

    # Search cache
    results = client.query_points(
        collection_name="semantic_cache",
        query=vector,
        limit=1
    ).points

    # Cache Hit
    if results and results[0].score >= SIMILARITY_THRESHOLD:

        best_match = results[0]

        return {
            "query": request.query,
            "answer": best_match.payload["answer"],
            "model": "cache",
            "status": "success",
            "cache_hit": True
        }

    # Cache Miss (temporary placeholder)
    answer = "This is a placeholder answer. We will connect an LLM soon."

    # Store new question and answer
    client.upsert(
        collection_name="semantic_cache",
        points=[
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "question": request.query,
                    "answer": answer
                }
            )
        ]
    )

    return {
        "query": request.query,
        "answer": answer,
        "model": "not-selected",
        "status": "success",
        "cache_hit": False
    }