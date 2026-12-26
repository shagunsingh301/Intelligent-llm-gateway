from fastapi import FastAPI
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

from app.database import SessionLocal
from app.models import RequestLog
from app.llm_client import get_llm_response
from app.model_router import select_model

import uuid
import time


app = FastAPI()

# Initialize embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Initialize Qdrant
client = QdrantClient(":memory:")

client.create_collection(
    collection_name="semantic_cache",
    vectors_config=models.VectorParams(
        size=384,
        distance=models.Distance.COSINE
    )
)

SIMILARITY_THRESHOLD = 0.80


# Request schema
class QueryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)


# Response schema
class QueryResponse(BaseModel):
    query: str
    answer: str
    model: str
    status: str
    cache_hit: bool
    input_tokens: int
    output_tokens: int
    latency_ms: float


# Save request analytics in SQLite
def save_request_log(
    query,
    model,
    cache_hit,
    input_tokens,
    output_tokens,
    latency_ms
):
    db = SessionLocal()

    try:
        log = RequestLog(
            query=query,
            model=model,
            cache_hit=cache_hit,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms
        )

        db.add(log)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Intelligent LLM Gateway is running!"
    }


# Main question endpoint
@app.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest):

    start_time = time.perf_counter()

    # 1. Generate embedding
    vector = embedding_model.encode(request.query).tolist()

    # 2. Search semantic cache
    results = client.query_points(
        collection_name="semantic_cache",
        query=vector,
        limit=1
    ).points

    # 3. Cache HIT
    if results and results[0].score >= SIMILARITY_THRESHOLD:

        best_match = results[0]

        latency = (time.perf_counter() - start_time) * 1000

        # Save cache-hit analytics
        save_request_log(
            query=request.query,
            model="cache",
            cache_hit=True,
            input_tokens=0,
            output_tokens=0,
            latency_ms=latency
        )

        return {
            "query": request.query,
            "answer": best_match.payload["answer"],
            "model": "cache",
            "status": "success",
            "cache_hit": True,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_ms": round(latency, 2)
        }

    # 4. Cache MISS: Select model
    selected_model = select_model(request.query)

    # 5. Call LLM
    llm_result = get_llm_response(
        request.query,
        selected_model
    )

    answer = llm_result["answer"]
    input_tokens = llm_result["input_tokens"]
    output_tokens = llm_result["output_tokens"]

    # 6. Store answer in Qdrant cache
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

    # 7. Calculate total latency
    latency = (time.perf_counter() - start_time) * 1000

    # 8. Save cache-miss analytics
    save_request_log(
        query=request.query,
        model=selected_model,
        cache_hit=False,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        latency_ms=latency
    )

    return {
        "query": request.query,
        "answer": answer,
        "model": selected_model,
        "status": "success",
        "cache_hit": False,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency, 2)
    }