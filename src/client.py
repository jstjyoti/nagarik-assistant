"""One place that creates the Gemini client.

The API key is read from the GEMINI_API_KEY environment variable automatically
by the SDK, so nothing secret lives in code. Get a key at:
https://aistudio.google.com/app/apikey
"""
from functools import lru_cache

from google import genai


@lru_cache(maxsize=1)
def get_client() -> "genai.Client":
    """Return a cached Gemini client. Picks up GEMINI_API_KEY from the env."""
    return genai.Client()