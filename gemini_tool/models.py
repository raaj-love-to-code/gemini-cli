"""Available Gemini models and their configurations.

All models verified working as of April 2026 via google-genai SDK.
All listed models support thinking/reasoning mode.
"""

MODELS = {
    # Gemini 3.1 family - latest generation (April 2026)
    "3.1-pro": "gemini-3.1-pro-preview",       # Best overall quality
    "3.1-flash-lite": "gemini-3.1-flash-lite-preview",  # Fast + light

    # Gemini 3.0 family
    "3-pro": "gemini-3-pro-preview",            # Strong reasoning
    "3-flash": "gemini-3-flash-preview",        # Balanced speed/quality

    # Gemini 2.5 family - stable, production-ready
    "2.5-pro": "gemini-2.5-pro",               # Best stable model
    "2.5-flash": "gemini-2.5-flash",           # Fast + capable
    "2.5-flash-lite": "gemini-2.5-flash-lite", # Lightest 2.5
}

# All current models support thinking — verified via API April 2026
THINKING_SUPPORTED_MODELS = set(MODELS.values())

# Thinking budget presets (token count for internal reasoning)
THINKING_PRESETS = {
    "none": 0,       # No internal reasoning (fastest)
    "low": 1024,     # Light reasoning
    "medium": 4096,  # Balanced
    "high": 8192,    # Deep reasoning
    "max": 16000,    # Maximum reasoning (slowest)
}

DEFAULT_MODEL = "2.5-pro"
DEFAULT_TEMPERATURE = 1.0
