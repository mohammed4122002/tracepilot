"""Illustrative USD per-million-token catalog; verify provider prices before use."""
MODEL_PRICES = {
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 2.50, "output": 10.00},
}

def estimate_cost(model: str | None, input_tokens: int, output_tokens: int) -> float:
    prices = MODEL_PRICES.get(model or "")
    if prices is None:
        return 0.0
    return (input_tokens * prices["input"] + output_tokens * prices["output"]) / 1_000_000
