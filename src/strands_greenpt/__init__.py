"""GreenPT model factory using the Strands OpenAI provider."""
import os

from strands.models.openai import OpenAIModel

DEFAULT_MODEL = "deepseek-v4.1-flash-1214"


def greenpt_model(
    model_id: str = DEFAULT_MODEL, *, api_key: str | None = None, stream: bool = True,
    params: dict | None = None,
) -> OpenAIModel:
    """Build a model with a GreenPT-only key and the EU Chat Completions endpoint.

    Omit api_key to read GREENPT_API_KEY. Pass params for model-specific options.
    """
    key = os.getenv("GREENPT_API_KEY") if api_key is None else api_key
    if not key or any(c.isspace() for c in key):
        raise ValueError("Set GREENPT_API_KEY or pass a GreenPT API key.")
    return OpenAIModel(
        client_args={"api_key": key, "base_url": "https://api.greenpt.ai/v1", "timeout": 120.0},
        model_id=model_id,
        stream=stream,
        params=dict(params or {}),
    )
