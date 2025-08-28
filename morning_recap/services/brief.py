import requests

from ..config import OPENAI_API_KEY, OPENAI_MODEL


def _parse_openai_response(response_json: dict, error_context: str) -> str:
    text = response_json.get("output_text") or ""
    if not text:
        out = []
        for item in response_json.get("output", []) or []:
            if item.get("type") == "message":
                for c in item.get("content", []) or []:
                    if c.get("type") in ("output_text", "text"):
                        out.append(c.get("text", ""))
        text = "\n".join([t for t in out if t]).strip()
    if not text:
        raise RuntimeError(f"{error_context}: empty response")
    return text.strip()


def _call_openai_api(prompt: str, temperature: float = 0.4, max_tokens: int = 500) -> str:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY missing")
    
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": OPENAI_MODEL, 
        "input": prompt, 
        "temperature": temperature, 
        "max_output_tokens": max_tokens
    }
    
    response = requests.post("https://api.openai.com/v1/responses", json=data, headers=headers)
    response.raise_for_status()
    return response.json()


def openai_news_brief(items: list[dict]) -> str:
    if not items:
        return "- No headlines."
    
    lines = []
    for i, it in enumerate(items, 1):
        lines.append(f"{i}. {it['title']}  (source: {it['source']})")
        if it["blurb"]:
            lines.append(f"   blurb: {it['blurb']}")
        lines.append(f"   url: {it['link']}")
    payload = "\n".join(lines)

    prompt = (
        "You are a sharp tech/news briefing editor.\n"
        "Given ITEMS with title/source/blurb/url, produce 4–7 Markdown bullets:\n"
        "- Each bullet: **linked title** then a one-line factual takeaway.\n"
        "- Merge duplicates; avoid repeating the same story from multiple sources.\n"
        "- Keep it concrete; avoid hype words. You may add a short tag at the end, e.g., (chips), (policy).\n"
        "- Output ONLY a bullet list; no headings or extra text.\n\n"
        "ITEMS:\n" + payload + "\n\n"
        "Now output the bullet list."
    )

    response_json = _call_openai_api(prompt, temperature=0.4, max_tokens=500)
    return _parse_openai_response(response_json, "OpenAI news brief")


def openai_weather_tts(weather: dict) -> str:
    cur = weather.get("current", {}) if weather else {}
    today = weather.get("today", {}) if weather else {}
    hi = today.get("high")
    lo = today.get("low")
    pop = today.get("precip_prob_max")
    facts = f"Now: {cur}. Today: high {hi}°F, low {lo}°F, precip {pop}%"
    
    prompt = (
        "You write concise morning weather briefings for text-to-speech.\n"
        "Given FACTS, produce 1–3 short sentences optimized for listening.\n"
        "At the end add one more sentence on clothing recommendations, for a male, based on the weather.\n"
        "Avoid symbols like °; say degrees if needed.\n"
        "Avoid hype and keep it factual and clear.\n\n"
        f"FACTS: {facts}\n\n"
        "Now output only the sentences."
    )
    
    response_json = _call_openai_api(prompt, temperature=0.4, max_tokens=500)
    return _parse_openai_response(response_json, "OpenAI weather tts")


def openai_news_tts(items: list[dict]) -> str:
    if not items:
        return "No major headlines overnight."
    
    lines = []
    for i, it in enumerate(items, 1):
        title = it.get("title", "").strip()
        source = it.get("source", "").strip()
        blurb = it.get("blurb", "").strip()
        lines.append(f"{i}. {title} (source: {source})")
        if blurb:
            lines.append(f"   blurb: {blurb}")
    payload = "\n".join(lines)
    
    prompt = (
        "You are a concise morning news radio presenter.\n"
        "Given ITEMS with title/source/blurb, write a 3–6 sentence spoken summary.\n"
        "Group related stories; avoid repeating duplicates.\n"
        "No URLs, no markdown, no list formatting.\n"
        "Keep it factual and crisp, suitable for text-to-speech.\n\n"
        "ITEMS:\n" + payload + "\n\n"
        "Now output only the sentences as plain text."
    )
    
    response_json = _call_openai_api(prompt, temperature=0.5, max_tokens=500)
    return _parse_openai_response(response_json, "OpenAI news tts")


__all__ = ["openai_news_brief", "openai_weather_tts", "openai_news_tts"]


