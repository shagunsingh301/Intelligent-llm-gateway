from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer


# 1. Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# 2. Connect to Qdrant
client = QdrantClient(":memory:")


# 3. Create collection
client.create_collection(
    collection_name="semantic_cache",
    vectors_config=models.VectorParams(
        size=384,
        distance=models.Distance.COSINE
    )
)


# 4. Original question and answer
question = "What is Java?"
answer = "Java is a programming language."


# 5. Convert original question into embedding
vector = model.encode(question).tolist()


# 6. Store question, answer and embedding in Qdrant
client.upsert(
    collection_name="semantic_cache",
    points=[
        models.PointStruct(
            id=1,
            vector=vector,
            payload={
                "question": question,
                "answer": answer
            }
        )
    ]
)

print("Question and answer stored successfully!")


# 7. New user question
new_question = "Explain Java to me."


# 8. Convert new question into embedding
new_vector = model.encode(new_question).tolist()


# 9. Search for similar questions in Qdrant
results = client.query_points(
    collection_name="semantic_cache",
    query=new_vector,
    limit=1
).points


# 10. Set similarity threshold
SIMILARITY_THRESHOLD = 0.80


# 11. Decide whether to use cache or call LLM
if results:

    best_match = results[0]

    print("Matched question:", best_match.payload["question"])
    print("Similarity:", best_match.score)

    if best_match.score >= SIMILARITY_THRESHOLD:

        print("\nCACHE HIT!")
        print("Answer:", best_match.payload["answer"])

    else:

        print("\nCACHE MISS!")
        print("We need to call the LLM.")

else:

    print("\nCACHE MISS!")
    print("We need to call the LLM.")