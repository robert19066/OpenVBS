# openvbs/ai.py
from __future__ import annotations

import os
from typing import Any, Iterable, Union

from dotenv import load_dotenv
import google.generativeai as genai

# Internal state to avoid double-configuring
_CONFIGURED = False


def setup_ai(env_path: str = ".env", api_key: str | None = None) -> None:
    """
    Initialize Google Generative AI configuration.
    - Loads GOOGLE_API_KEY from .env or env if not provided explicitly.
    - Safe to call multiple times; it configures once.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    load_dotenv(env_path)

    key = api_key or os.getenv("GOOGLE_API_KEY")
    if not key or not str(key).strip():
        raise ValueError("GOOGLE_API_KEY not found. Provide it via .env or setup_ai(api_key=...).")

    genai.configure(api_key=key)
    _CONFIGURED = True


def _ensure_configured() -> None:
    if not _CONFIGURED:
        # Try default setup; will raise a clear error if key missing
        setup_ai()


def _validate_prompt(prompt: Any) -> Any:
    """
    Acceptable prompt types:
      - str (non-empty, after strip)
      - list/tuple of parts (SDK-compatible), must not be empty
    """
    if isinstance(prompt, str):
        if not prompt.strip():
            raise ValueError("promptAI requires a non-empty string prompt.")
        return prompt

    if isinstance(prompt, (list, tuple)):
        if len(prompt) == 0:
            raise ValueError("promptAI requires a non-empty list/tuple of parts.")
        return prompt

    raise TypeError(
        f"Unsupported prompt type: {type(prompt).__name__}. "
        "Use a non-empty string or a list/tuple of parts."
    )


def _extract_text(response: Any) -> str:
    """
    Robustly extract text from the Gemini response.
    Falls back to candidate parts when response.text is empty.
    """
    # Fast path
    text = getattr(response, "text", None)
    if text and str(text).strip():
        return str(text).strip()

    # Fallback: join text parts across candidates
    parts: list[str] = []
    for cand in getattr(response, "candidates", []) or []:
        content = getattr(cand, "content", None)
        if not content:
            continue
        for part in getattr(content, "parts", []) or []:
            t = getattr(part, "text", None)
            if t:
                parts.append(str(t))

    combined = "\n".join(p for p in parts if str(p).strip()).strip()
    if not combined:
        raise RuntimeError("Model returned an empty response (no text parts).")
    return combined


def promptAI(
    prompt: Union[str, Iterable[Any]],
    model_name: str = "models/gemini-2.5-pro",
    temperature: float = 0.7,
    max_output_tokens: int | None = None,
    top_p: float | None = None,
    top_k: int | None = None,
    safety_settings: dict | None = None,
) -> str:
    """
    Send a prompt to Gemini and return response text.

    Parameters:
      - prompt: non-empty string or list/tuple of parts
      - model_name: e.g., "gemini-pro" or "gemini-1.5-pro"
      - temperature, max_output_tokens, top_p, top_k: generation config
      - safety_settings: pass-through to SDK if you need custom safety

    Raises:
      - ValueError/TypeError on invalid/empty prompt
      - RuntimeError on empty model response
      - Exceptions from the SDK are surfaced with context
    """
    _ensure_configured()
    valid_prompt = _validate_prompt(prompt)

    generation_config = {
        "temperature": temperature,
    }
    if max_output_tokens is not None:
        generation_config["max_output_tokens"] = max_output_tokens
    if top_p is not None:
        generation_config["top_p"] = top_p
    if top_k is not None:
        generation_config["top_k"] = top_k

    model = genai.GenerativeModel(model_name=model_name)

    try:
        response = model.generate_content(
            valid_prompt,
            generation_config=generation_config if generation_config else None,
            safety_settings=safety_settings,
        )
    except Exception as e:
        raise RuntimeError(f"Model generate_content failed: {e}") from e

    return _extract_text(response)
