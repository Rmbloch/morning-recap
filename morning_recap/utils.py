import re
from html import unescape
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
from typing import Tuple, Any, Optional

from .config import ZIP_DEFAULT, ZIP_INFO


def local_midnight_iso(zip_code: str) -> str:
    info = ZIP_INFO.get(zip_code, ZIP_INFO[ZIP_DEFAULT])
    tz = ZoneInfo(info["tz"])
    midnight = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    return midnight.astimezone(timezone.utc).isoformat()


def latlon(zip_code: str) -> tuple[float, float]:
    info = ZIP_INFO.get(zip_code, ZIP_INFO[ZIP_DEFAULT])
    return info["lat"], info["lon"]


def shorten(s: str, n: int = 220) -> str:
    if not s:
        return ""
    cleaned = s.replace("\r", " ").replace("\n", " ").strip()
    return cleaned[:n] + "…" if len(cleaned) > n else cleaned


def sanitize_link(url: str) -> str:
    if not url:
        return ""
    
    url = url.strip().replace("\n", "").replace(" ", "")
    
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return ""
        
        tracking_prefixes = ("utm_", "ref", "trk", "trkemail", "lipi", "midtoken", "midsig", "eid", "o")
        clean_params = [
            (key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=False)
            if not key.lower().startswith(tracking_prefixes)
        ]
        
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", urlencode(clean_params), ""))
    except Exception:
        return ""


def strip_html(s: str) -> str:
    if not s:
        return ""
    
    text = unescape(s)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def host_from_url(url: str) -> str:
    try:
        return urlparse(url).netloc.replace("www.", "")
    except Exception:
        return ""


def clean_sender(sender: str) -> str:
    sender = sender or ""
    name = sender.split("<")[0].strip().strip('"').strip("'")
    return name if name else sender


def format_email_list(headers_list: list[dict], max_count: int = None) -> list[str]:
    if not headers_list:
        return []
    
    email_lines = []
    items_to_process = headers_list[:max_count] if max_count else headers_list
    
    for header in items_to_process:
        sender = clean_sender(header.get("from", ""))
        subject = header.get("subject", "(no subject)")
        email_lines.append(f"- {shorten(sender, 80)} — {shorten(subject, 200)}")
    
    return email_lines


def format_email_tts(headers_list: list[dict], max_count: int = 25) -> list[str]:
    if not headers_list:
        return []
    
    email_lines = []
    items_to_process = headers_list[:max_count]
    
    for header in items_to_process:
        sender = clean_sender(header.get("from", ""))
        subject = header.get("subject", "(no subject)")
        email_lines.append(f"From {sender}: {subject}.")
    
    return email_lines


def safe_fetch_data(fetch_func, error_prefix: str = "Data unavailable") -> Tuple[Any, Optional[str]]:
    try:
        return fetch_func(), None
    except Exception as e:
        return None, f"{error_prefix}: {e}"


__all__ = [
    "local_midnight_iso",
    "latlon", 
    "shorten",
    "sanitize_link",
    "strip_html",
    "host_from_url",
    "clean_sender",
    "format_email_list",
    "format_email_tts",
    "safe_fetch_data",
]