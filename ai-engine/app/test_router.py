from model_router import select_model

questions = [
    "What is Java?",
    "Explain inheritance",
    "Design a distributed banking system",
    "Explain microservices architecture"
]

for question in questions:
    model = select_model(question)

    print("Question:", question)
    print("Selected model:", model)
    print("----------------------")