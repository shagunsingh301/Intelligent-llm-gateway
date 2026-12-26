from fastapi import FastAPI
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

from app.database import SessionLocal
from fastapi.middleware.cors import CORSMiddleware
from app.models import RequestLog
from app.llm_client import get_llm_response
from app.model_router import select_model
from app.cost_calculator import calculate_cost

import uuid
import time


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Initialize Qdrant
client = QdrantClient(path="./qdrant_data")

if not client.collection_exists("semantic_cache"):
    client.create_collection(
        collection_name="semantic_cache",
        vectors_config=VectorParams(
            size=384,
            distance=Distance.COSINE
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
    input_tokens: int
    output_tokens: int
    latency_ms: float
    estimated_cost: float


# Save request analytics in SQLite
def save_request_log(
    query,
    model,
    cache_hit,
    input_tokens,
    output_tokens,
    latency_ms,
    estimated_cost
):
    db = SessionLocal()

    try:
        log = RequestLog(
            query=query,
            model=model,
            cache_hit=cache_hit,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
            estimated_cost=estimated_cost
        )

        db.add(log)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


@app.get("/")
def home():
    return {
        "message": "Intelligent LLM Gateway is running!"
    }
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Intelligent LLM Gateway"
    }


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

        # No LLM API call, so API cost is zero
        estimated_cost = 0.0

        save_request_log(
            query=request.query,
            model="cache",
            cache_hit=True,
            input_tokens=0,
            output_tokens=0,
            latency_ms=latency,
            estimated_cost=estimated_cost
        )

        return {
            "query": request.query,
            "answer": best_match.payload["answer"],
            "model": "cache",
            "status": "success",
            "cache_hit": True,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_ms": round(latency, 2),
            "estimated_cost": estimated_cost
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

    # 6. Calculate estimated API cost
    estimated_cost = calculate_cost(
        selected_model,
        input_tokens,
        output_tokens
    )

    # 7. Store answer in Qdrant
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

    # 8. Calculate latency
    latency = (time.perf_counter() - start_time) * 1000

    # 9. Save analytics in SQLite
    save_request_log(
        query=request.query,
        model=selected_model,
        cache_hit=False,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        latency_ms=latency,
        estimated_cost=estimated_cost
    )

    return {
        "query": request.query,
        "answer": answer,
        "model": selected_model,
        "status": "success",
        "cache_hit": False,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency, 2),
        "estimated_cost": estimated_cost
    }


@app.get("/analytics")
def get_analytics():

    db = SessionLocal()

    try:
        logs = db.query(RequestLog).all()

        total_requests = len(logs)

        cache_hits = sum(1 for log in logs if log.cache_hit)

        cache_misses = total_requests - cache_hits

        total_tokens = sum(
            log.input_tokens + log.output_tokens
            for log in logs
        )

        total_cost = sum(
            log.estimated_cost for log in logs
        )

        average_latency = (
            sum(log.latency_ms for log in logs) / total_requests
            if total_requests > 0 else 0
        )

        cache_hit_rate = (
            (cache_hits / total_requests) * 100
            if total_requests > 0 else 0
        )

                # Calculate model-wise statistics
        model_stats = {}

        for log in logs:
            if log.model == "cache":
                continue

            if log.model not in model_stats:
                model_stats[log.model] = {
                    "requests": 0,
                    "tokens": 0,
                    "estimated_cost_usd": 0.0
                }

            model_stats[log.model]["requests"] += 1

            model_stats[log.model]["tokens"] += (
                log.input_tokens + log.output_tokens
            )

            model_stats[log.model]["estimated_cost_usd"] += (
                log.estimated_cost
            )

        model_usage = [
            {
                "model": model,
                "requests": stats["requests"],
                "tokens": stats["tokens"],
                "estimated_cost_usd": round(
                    stats["estimated_cost_usd"], 10
                )
            }
            for model, stats in model_stats.items()
        ]

        return {
            "total_requests": total_requests,
            "cache_hits": cache_hits,
            "cache_misses": cache_misses,
            "cache_hit_rate_percent": round(cache_hit_rate, 2),
            "total_tokens": total_tokens,
            "total_estimated_cost_usd": round(total_cost, 10),
            "average_latency_ms": round(average_latency, 2),
            "model_usage": model_usage
        }

    finally:
        db.close()

@app.get("/requests")
def get_recent_requests():
    db = SessionLocal()

    try:
        logs = (
            db.query(RequestLog)
            .order_by(RequestLog.id.desc())
            .limit(20)
            .all()
        )

        return [
            {
                "id": log.id,
                "query": log.query,
                "model": log.model,
                "cache_hit": log.cache_hit,
                "input_tokens": log.input_tokens,
                "output_tokens": log.output_tokens,
                "latency_ms": log.latency_ms,
                "estimated_cost": log.estimated_cost
            }
            for log in logs
        ]

    finally:
        db.close()