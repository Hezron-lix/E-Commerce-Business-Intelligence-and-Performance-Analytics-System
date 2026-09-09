# src/config.py
# Layer 3 — LLM Configuration
# Per 04_AI_LAYER_SPEC.md Section 1 (exact implementation).
# Never hard-code API keys. Always read from environment.

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

LLM_API_KEY  = os.environ.get("LLM_API_KEY")
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "openai")   # "openai" or "gemini"
LLM_MODEL    = os.environ.get("LLM_MODEL",    "gpt-4o-mini")  # keep cheap — 1-2 calls per run


def require_api_key() -> str:
    """
    Returns the API key or raises EnvironmentError with setup instructions.
    Called by insights.py at call time, not at import time, so that test_fallback.py
    can import modules without needing a real key.
    """
    if not LLM_API_KEY:
        raise EnvironmentError(
            "LLM_API_KEY not set. Copy .env.example to .env and add your key, "
            "or export it as an environment variable. Never hard-code API keys."
        )
    return LLM_API_KEY
