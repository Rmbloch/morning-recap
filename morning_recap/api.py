from datetime import datetime, timezone

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse, PlainTextResponse

from .config import ZIP_DEFAULT
from .security import require_auth
from .utils import local_midnight_iso, shorten, clean_sender, format_email_list, format_email_tts, safe_fetch_data
from .services.weather import fetch_weather
from .services.news import fetch_news, local_news_brief
from .services.gmail import gmail_headers_since
from .services.brief import openai_news_brief, openai_weather_tts, openai_news_tts


router = APIRouter()


@router.get("/health")
def health():
    return {"ok": True, "time": datetime.now(timezone.utc).isoformat()}


@router.get("/morning")
def morning(
    zip: str = ZIP_DEFAULT,
    include_raw: bool = False,
    authorization: str | None = Header(default=None),
):
    require_auth(authorization)

    since = local_midnight_iso(zip)

    # Fetch all data with consistent error handling
    weather, w_err = safe_fetch_data(lambda: fetch_weather(zip), "Weather unavailable")
    news_items, n_err = safe_fetch_data(lambda: fetch_news(limit=8), "News unavailable")
    headers_list, gmail_err = safe_fetch_data(lambda: gmail_headers_since(since, maxn=500), "Gmail unavailable")
    
    # Set defaults for failed fetches
    weather = weather or {}
    news_items = news_items or []
    headers_list = headers_list or []

    # Build Weather text
    weather_txt = w_err or "Weather unavailable."
    if weather:
        try:
            weather_txt = openai_weather_tts(weather)
        except Exception:
            weather_txt = "Error generating weather text using cloud llm"

    # Build News markdown
    if news_items:
        try:
            news_md = openai_news_brief(news_items)
        except Exception:
            news_md = local_news_brief(news_items)
    else:
        news_md = local_news_brief(news_items) if not n_err else f"- {n_err}"

    # Build Email list (Sender — Subject)
    email_lines = format_email_list(headers_list)
    email_block = "\n".join(email_lines) if email_lines else (gmail_err or "- No new emails.")

    # Assemble final markdown
    markdown = (
        "## Weather\n"
        f"- {weather_txt}\n\n"
        "## Top Headlines\n"
        f"{news_md}\n\n"
        "## Overnight Email\n"
        f"{email_block}"
    )

    resp = {
        "since": since,
        "zip": zip,
        "markdown": markdown,
        "meta": {
            "email_count": len(headers_list),
            "news_count": len(news_items),
            "weather_ok": bool(weather),
            "privacy": "Emails listed locally (sender + subject only); weather/news summarized via OpenAI.",
        },
    }
    if include_raw:
        resp["raw"] = {"headers": headers_list, "weather": weather, "news": news_items}
    return JSONResponse(resp)



@router.get("/morning/tts")
def morning_tts(
    zip: str = ZIP_DEFAULT,
    authorization: str | None = Header(default=None),
):
    require_auth(authorization)

    since = local_midnight_iso(zip)

    # Fetch all data with consistent error handling
    weather, w_err = safe_fetch_data(lambda: fetch_weather(zip), "Weather unavailable")
    news_items, n_err = safe_fetch_data(lambda: fetch_news(limit=8), "News unavailable")
    headers_list, gmail_err = safe_fetch_data(lambda: gmail_headers_since(since, maxn=500), "Gmail unavailable")
    
    # Set defaults for failed fetches
    weather = weather or {}
    news_items = news_items or []
    headers_list = headers_list or []

    # Build TTS-friendly text
    sections = []

    # Weather section
    if weather:
        try:
            weather_txt = openai_weather_tts(weather)
        except Exception:
            weather_txt = "I'm sorry, I'm having trouble generating weather text using cloud llm"
        sections.append("Weather: " + weather_txt)
    else:
        sections.append("Weather: " + (w_err or "unavailable."))

    # News section
    if news_items:
        try:
            news_txt = openai_news_tts(news_items)
        except Exception:
            news_txt = "Top headlines: " + "; ".join([it.get('title', '') for it in news_items[:5] if it.get('title')]) + "."
    else:
        news_txt = n_err or "No major headlines overnight."
    sections.append(news_txt)

    # Email section (no AI): sender and subject
    email_lines = format_email_tts(headers_list, max_count=25)
    if email_lines:
        emails_txt = "Overnight email: " + " ".join(email_lines)
    else:
        emails_txt = "Overnight email: " + (gmail_err or "No new emails.")
    sections.append(emails_txt)

    body = "\n\n".join(sections).strip()
    return PlainTextResponse(content=body)

