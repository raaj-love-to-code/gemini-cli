"""Gemini API client wrapper."""

import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

from .models import MODELS, THINKING_SUPPORTED_MODELS, THINKING_PRESETS


def get_client() -> genai.Client:
    """Initialize and return Gemini client using GEMINI_API_KEY from env."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not set. "
            "Add it to your .env file or export it in your shell."
        )
    return genai.Client(api_key=api_key)


def resolve_model(model_alias: str) -> str:
    """Resolve a short alias (e.g. '2.5-pro') to a full model ID."""
    # Already a full model ID
    if model_alias.startswith("gemini-"):
        return model_alias
    if model_alias in MODELS:
        return MODELS[model_alias]
    raise ValueError(
        f"Unknown model '{model_alias}'. "
        f"Available aliases: {', '.join(MODELS.keys())}"
    )


def generate_text(
    prompt: str,
    *,
    model: str = "2.5-pro",
    system: str | None = None,
    thinking: str = "none",
    temperature: float = 1.0,
) -> dict:
    """
    Generate text using a Gemini model.

    Args:
        prompt:      The user prompt / instruction.
        model:       Model alias (e.g. '2.5-pro') or full model ID.
        system:      Optional system instruction prepended to the request.
        thinking:    Thinking budget preset: none | low | medium | high | max.
                     Only applied when the model supports thinking.
        temperature: Sampling temperature (0.0–2.0). Lower = more deterministic.

    Returns:
        dict with keys:
            text       – generated text
            model      – resolved model ID used
            thinking   – thinking text if available, else None
            usage      – token usage dict (prompt, candidates, total)
    """
    client = get_client()
    model_id = resolve_model(model)

    config_kwargs: dict = {"temperature": temperature}

    if system:
        config_kwargs["system_instruction"] = system

    if thinking in THINKING_PRESETS and model_id in THINKING_SUPPORTED_MODELS:
        budget = THINKING_PRESETS[thinking]
        if budget > 0:
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_budget=budget
            )

    response = client.models.generate_content(
        model=model_id,
        contents=prompt,
        config=types.GenerateContentConfig(**config_kwargs),
    )

    # Extract thinking text if present
    thinking_text = None
    generated_text = ""
    for part in response.candidates[0].content.parts:
        if hasattr(part, "thought") and part.thought:
            thinking_text = part.text
        else:
            generated_text += part.text

    usage = {}
    if response.usage_metadata:
        usage = {
            "prompt_tokens": response.usage_metadata.prompt_token_count,
            "candidates_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count,
        }

    return {
        "text": generated_text,
        "model": model_id,
        "thinking": thinking_text,
        "usage": usage,
    }
