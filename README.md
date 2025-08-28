# Morning Recap API

My personal morning briefing service that I built to streamline my daily routine. Instead of checking multiple apps every morning, I get a single API call with weather, overnight emails, and news headlines - all formatted for easy consumption.

## 🌅 What It Does

This FastAPI service running on my Raspberry Pi gives me:

- **📧 Overnight emails** - Subject lines and senders (processed locally for privacy)
- **🌤️ Weather summary** - Current conditions and today's forecast for Pittsburgh
- **📰 News headlines** - Top stories from HN, Reuters, and AP News with AI summaries
- **🔊 Text-to-speech ready** - Clean output for voice assistants or audio consumption

## 🔧 Technical Approach

### Architecture Decisions
- **FastAPI** for modern async Python web framework
- **Modular services** for weather, news, Gmail - easy to extend or swap out
- **Error resilience** - each data source fails gracefully if unavailable
- **AI enhancement** - OpenAI for better summaries, but works without it (no longer works without an llm)

### Some Features I was Aware of While Developing
- **Privacy-first email handling** - Gmail OAuth scopes limited to read-only, subjects only
- **Efficient caching patterns** - Smart deduplication of news stories across sources
- **Clean data pipeline** - Raw data → sanitization → formatting → output
- **Production deployment** - Proper systemd service with security hardening

## 🚀 API Examples

The API is dead simple - just two main endpoints:

```bash
# Markdown formatted for web/apps
GET /morning?zip=15213
Authorization: Bearer <token>

# Plain text optimized for TTS
GET /morning/tts?zip=15213
Authorization: Bearer <token>
```

Sample output (markdown endpoint):
```markdown
## Weather
- Currently 42°F and cloudy. Today's high will be 58°F with a 20% chance of rain. Consider a light jacket.

## Top Headlines
- **[New AI Model Shows Promise](https://example.com)** — OpenAI releases GPT-5 with improved reasoning capabilities (openai)
- **[Market Update](https://example.com)** — Tech stocks rise on earnings optimism (reuters)

## Overnight Email
- John Smith — Meeting rescheduled to 2pm tomorrow
- GitHub — Your workflow run completed successfully
```

## 🛠️ Implementation Details

### Core Components

**Data Services** (`morning_recap/services/`)
- `weather.py` - Open-Meteo API integration
- `news.py` - RSS feed aggregation with deduplication
- `gmail.py` - Gmail API with OAuth2 flow
- `brief.py` - OpenAI integration for AI summaries

**Infrastructure** 
- Runs on Raspberry Pi 4 with Tailscale for secure access
- Systemd service for reliability 
- Bearer token auth for basic security
- Structured logging and error handling

### Interesting Code Patterns

**Safe data fetching with graceful degradation:**
```python
def safe_fetch_data(fetch_func, error_prefix="Data unavailable"):
    try:
        return fetch_func(), None
    except Exception as e:
        return None, f"{error_prefix}: {e}"
```

**Smart news deduplication:**
```python
# Prioritize diversity - prefer first story from each source
priority = 0 if item["source"] not in seen_hosts else 1
ranked_items.append((priority, item))
```

## 🔒 Privacy & Security

Since this handles personal email data:
- **Local processing only** - email content never leaves the device
- **Minimal Gmail scopes** - read-only access to headers only
- **Optional authentication** - Bearer token protection when deployed
- **No logging of sensitive data** - structured logging excludes email content

## 🚀 Deployment

I run this off my Raspberry Pi with Tailscale for secure remote access, but you can deploy it however you want.

The `/deploy` folder has systemd service files and environment templates if you want to set up something similar.

## 💭 Why I Built This

I was tired of my morning routine involving:
1. Check weather app
2. Scan email for urgent items  
3. Browse HN/news sites
4. Try to mentally synthesize it all

**Now I have a simple apple shortcut script that plays 'Should I Stay or Should I Go' and then gives me a morning brief. Inspired by 'Jarvis' from IronMan.**

Plus it was a fun way to explore:
- FastAPI ecosystem and modern Python web development
- Gmail API and OAuth2 flows
- RSS feed processing and content deduplication
- AI API integration
- Production Python deployment on Raspberry Pi

## 🔧 Setup

If you want to run this yourself:

1. **Clone and install dependencies**
```bash
git clone https://github.com/yourusername/morning-recap.git
cd morning-recap
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

2. **Gmail API setup** 
- Enable Gmail API in Google Cloud Console
- Create OAuth2 credentials
- Run the OAuth flow to generate `token.json`

3. **Configure environment**
```bash
cp deploy/env.example .env
# Edit .env with your API keys and auth token
```

4. **Update location settings**
```python
# In morning_recap/config.py, add your ZIP code:
ZIP_INFO = {
    "15213": {"lat": 40.444, "lon": -79.953, "tz": "America/New_York"},
    "YOUR_ZIP": {"lat": YOUR_LAT, "lon": YOUR_LON, "tz": "YOUR_TIMEZONE"},
}
```

5. **Run it**
```bash
uvicorn app:app --host 0.0.0.0 --port 8765
```

## 📁 Project Structure

```
morning-recap/
├── app.py                    # ASGI entry point
├── morning_recap/           
│   ├── api.py              # FastAPI routes
│   ├── config.py           # Settings and data sources
│   ├── utils.py            # Helper functions  
│   └── services/           # Data source integrations
└── deploy/                 # Production deployment files
```

## 🤝 Contributing

This is primarily a personal project, but if you find it useful and want to contribute improvements or add features, PRs are welcome!

---

*Built with Python, FastAPI, and a desire to optimize my morning routine* ☕