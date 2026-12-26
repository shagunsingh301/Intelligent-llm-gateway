from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_similarity(sentence1: str, sentence2: str):
    embedding1 = model.encode(sentence1)
    embedding2 = model.encode(sentence2)

    similarity = cos_sim(embedding1, embedding2)

    return similarity.item()


if __name__ == "__main__":

    question1 = "What is machine learning?"

    test_questions = [
        "Explain machine learning in simple words.",
        "Define machine learning.",
        "What does machine learning mean?",
        "Tell me about machine learning."
    ]

    for question in test_questions:
        score = calculate_similarity(question1, question)

        print("\nOriginal:", question1)
        print("New:", question)
        print("Similarity:", round(score, 4))

        if score >= 0.80:
            print("Result: HIT")
        else:
            print("Result: MISS")
