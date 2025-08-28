import os
from typing import Dict, List

# ---------- Location Config ----------
ZIP_DEFAULT = "15213"

# Minimal ZIP mapping (extend as needed)
ZIP_INFO: Dict[str, Dict[str, str | float]] = {
    "15213": {"lat": 40.444, "lon": -79.953, "tz": "America/New_York"}
}

# ---------- Authentication ----------
AUTH_TOKEN = os.getenv("AUTH_TOKEN")  # optional Bearer token

# ---------- OpenAI Configuration ----------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ---------- Data Sources ----------
# News feeds
FEEDS: List[str] = [
    "https://news.ycombinator.com/rss",
    "https://feeds.reuters.com/reuters/topNews", 
    "https://www.apnews.com/apf-topnews?format=xml",
]

# Gmail scopes
SCOPES: List[str] = ["https://www.googleapis.com/auth/gmail.readonly"]

# ---------- HTTP Defaults ----------
USER_AGENT = "morning-recap/3.2 (+local)"


# ---------- Validation ----------
def validate_config():
    """Basic configuration validation."""
    if ZIP_DEFAULT not in ZIP_INFO:
        raise ValueError(f"Default ZIP {ZIP_DEFAULT} not found in ZIP_INFO")


__all__ = [
    "ZIP_DEFAULT",
    "ZIP_INFO", 
    "AUTH_TOKEN",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "FEEDS",
    "SCOPES", 
    "USER_AGENT",
    "validate_config",
]
