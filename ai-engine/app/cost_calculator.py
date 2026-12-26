# Groq pricing in USD per 1 million tokens

MODEL_PRICING = {
    "groq/openai/gpt-oss-20b": {
        "input": 0.17,
        "output": 0.36
    },

    "groq/openai/gpt-oss-120b": {
        "input": 0.33,
        "output": 0.71
    }
}


def calculate_cost(model, input_tokens, output_tokens):

    if model not in MODEL_PRICING:
        raise ValueError(f"Pricing not configured for model: {model}")

    input_price = MODEL_PRICING[model]["input"]
    output_price = MODEL_PRICING[model]["output"]

    input_cost = (input_tokens / 1_000_000) * input_price

    output_cost = (output_tokens / 1_000_000) * output_price

    total_cost = input_cost + output_cost

    return round(total_cost, 10)