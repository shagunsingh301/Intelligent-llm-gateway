def select_model(question: str):

    complex_keywords = [
        "architecture",
        "distributed system",
        "system design",
        "scalability",
        "optimization",
        "compare",
        "trade-offs",
        "design"
    ]

    question_lower = question.lower()

    for keyword in complex_keywords:
        if keyword in question_lower:
            return "groq/openai/gpt-oss-120b"

    return "groq/openai/gpt-oss-20b"