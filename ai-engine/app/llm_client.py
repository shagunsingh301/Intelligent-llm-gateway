import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()


def get_llm_response(question: str, selected_model: str):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found!")

    response = completion(
        model=selected_model,
        messages=[
            {
                "role": "user",
                "content": question
            }
        ],
        api_key=api_key
    )

    return {
        "answer": response.choices[0].message.content,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens
    }