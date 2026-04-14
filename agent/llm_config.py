"""
LLM selection for browser-use.

Gemini (Google AI Studio) is the default path: set GEMINI_API_KEY (or GOOGLE_API_KEY).
Typical free-tier / low-cost models on the Gemini API are Flash and Flash-Lite variants;
see https://ai.google.dev/gemini-api/docs/models for current names and quotas.

Model fallback: Agent uses `fallback_llm` when the primary hits rate limits or provider errors.
"""

from __future__ import annotations

import os

from browser_use.llm.base import BaseChatModel
from browser_use import ChatGoogle, ChatOpenAI

# Primary first; second is passed to Agent as fallback_llm (same API key).
# Names must work with browser_use.ChatGoogle (google-genai).
DEFAULT_GEMINI_MODEL_CHAIN: list[str] = [
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-flash-latest",
]


def _gemini_api_key() -> str | None:
    k = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    return k or None


def _openai_api_key() -> str | None:
    k = (os.environ.get("OPENAI_API_KEY") or "").strip()
    return k or None


def _parse_model_chain() -> list[str]:
    raw = (os.environ.get("GEMINI_MODEL_LIST") or "").strip()
    if raw:
        return [p.strip() for p in raw.split(",") if p.strip()]
    primary = (os.environ.get("GEMINI_MODEL") or "").strip()
    secondary = (os.environ.get("GEMINI_FALLBACK_MODEL") or "").strip()
    if primary and secondary:
        return [primary, secondary]
    if primary:
        return [primary]
    return list(DEFAULT_GEMINI_MODEL_CHAIN)


def _distinct_fallback_model(primary: str, chain: list[str]) -> str:
    for m in chain[1:]:
        if m != primary:
            return m
    for m in DEFAULT_GEMINI_MODEL_CHAIN:
        if m != primary:
            return m
    return "gemini-2.0-flash"


def build_llms() -> tuple[BaseChatModel, BaseChatModel | None]:
    """
    Return (primary_llm, fallback_llm).

    Priority:
      1) Gemini if GEMINI_API_KEY or GOOGLE_API_KEY is set
      2) Else OpenAI if OPENAI_API_KEY is set
    """
    gkey = _gemini_api_key()
    okey = _openai_api_key()

    if gkey:
        chain = _parse_model_chain()
        primary_name = chain[0]
        primary = ChatGoogle(model=primary_name, api_key=gkey)

        if len(chain) > 1:
            fb_name = chain[1]
            fallback: BaseChatModel | None = ChatGoogle(model=fb_name, api_key=gkey)
        elif okey:
            fallback = ChatOpenAI(
                model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
                api_key=okey,
            )
        else:
            fb_name = _distinct_fallback_model(primary_name, chain)
            fallback = (
                ChatGoogle(model=fb_name, api_key=gkey)
                if fb_name != primary_name
                else None
            )
        return primary, fallback

    if okey:
        llm = ChatOpenAI(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            api_key=okey,
        )
        return llm, None

    raise RuntimeError(
        "No LLM API key found. Set GEMINI_API_KEY (recommended, Google AI Studio) "
        "or GOOGLE_API_KEY, or set OPENAI_API_KEY. Copy .env.example to .env and fill a key."
    )
