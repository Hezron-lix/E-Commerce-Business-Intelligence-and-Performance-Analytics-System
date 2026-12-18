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

# Read single key for backwards compatibility, or multi-keys
_legacy_key = os.environ.get("LLM_API_KEY", "")
_multi_keys = os.environ.get("LLM_API_KEYS", "")
_gemini_key = os.environ.get("GEMINI_API_KEY", "")

if _multi_keys:
    LLM_API_KEYS = [k.strip() for k in _multi_keys.split(",") if k.strip()]
elif _legacy_key:
    LLM_API_KEYS = [_legacy_key.strip()]
else:
    LLM_API_KEYS = []

LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "gemini")   # "openai" or "gemini"
LLM_MODEL    = os.environ.get("LLM_MODEL",    "gemini-3.5-flash-lite")  # keep fast & cheap — 1-2 calls per run
LIVE_ONLY    = os.environ.get("LIVE_ONLY",    "false").strip().lower() in ("1", "true", "yes")

_key_index = 0

def get_next_key() -> str:
    """
    Returns the next API key in the rotation, or raises EnvironmentError with setup instructions.
    """
    global _key_index
    if not LLM_API_KEYS:
        raise EnvironmentError(
            "LLM_API_KEYS not set. Copy .env.example to .env and add your key(s), "
            "or export it as an environment variable. Never hard-code API keys."
        )
    key = LLM_API_KEYS[_key_index % len(LLM_API_KEYS)]
    _key_index += 1
    return key

def get_gemini_api_key() -> str:
    """
    Returns the Gemini API key from environment variables.
    """
    if _gemini_key:
        return _gemini_key.strip()
    if LLM_API_KEYS:
        return LLM_API_KEYS[0]
    return ""
