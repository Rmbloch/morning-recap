import requests
import feedparser

from ..config import FEEDS, USER_AGENT
from ..utils import sanitize_link, host_from_url, strip_html


def _get_entry_description(entry):
    return (
        getattr(entry, "summary", "") 
        or getattr(entry, "description", "") 
        or (entry.content[0].value if hasattr(entry, "content") and entry.content else "")
    )


def fetch_news(limit: int = 8):
    seen, out = set(), []
    headers = {"User-Agent": USER_AGENT}
    
    for feed_url in FEEDS:
        try:
            response = requests.get(feed_url, headers=headers)
            feed_data = feedparser.parse(response.content)
            
            for entry in feed_data.entries[:limit]:
                title = getattr(entry, "title", "").strip()
                link = sanitize_link(getattr(entry, "link", ""))
                
                if not title or not link:
                    continue
                    
                host = host_from_url(link)
                raw_desc = _get_entry_description(entry)
                blurb = strip_html(raw_desc)[:280]
                
                key = (title, host)
                if key in seen:
                    continue
                    
                seen.add(key)
                out.append({"title": title, "link": link, "source": host, "blurb": blurb})
        except Exception:
            pass

    seen_hosts = set()
    ranked_items = []
    
    for item in out:
        priority = 0 if item["source"] not in seen_hosts else 1
        ranked_items.append((priority, item))
        seen_hosts.add(item["source"])
    
    ranked_items.sort(key=lambda x: x[0])
    return [item for _, item in ranked_items][:limit]


def local_news_brief(items: list[dict]) -> str:
    if not items:
        return "- No headlines."
    lines = []
    for it in items:
        if it["blurb"]:
            lines.append(f"- [{it['title']}]({it['link']}) — {it['blurb']}")
        else:
            src = f" ({it['source']})" if it["source"] else ""
            lines.append(f"- [{it['title']}]({it['link']}){src}")
    return "\n".join(lines)


__all__ = ["fetch_news", "local_news_brief"]


