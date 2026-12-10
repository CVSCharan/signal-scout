# SignalScout — Multi-Source Content & Social Intelligence Agent

> **Track:** Track A/B — Learning Tier 2/3 -> Micro-SaaS (Google ADK · Python)
> **Status:** Implemented & Unit-Tested (`v0.1.0`)

SignalScout is a multi-agent Google ADK (`google-adk`) Python pipeline that collects signals in parallel across **Web Articles**, **YouTube Transcripts**, and **Web Search**, then synthesizes them into an actionable Markdown intelligence brief using \$0 open-source tools.

---

## Architecture

```text
User Goal (Topic / URL / YouTube Video)
 └── signal_scout_pipeline (SequentialAgent)
       ├── parallel_collectors (ParallelAgent)
       │     ├── web_collector     (fetch_web_article -> state["web_signals"])
       │     ├── youtube_collector (fetch_youtube_transcript -> state["youtube_signals"])
       │     └── search_collector  (search_web_signals -> state["search_signals"])
       └── synthesizer_agent       -> Structured Intelligence Brief
```

---

## Prerequisites

- **Python:** 3.11+ (tested on Python 3.14)
- **API Key:** A Google AI Studio `GEMINI_API_KEY`
- **Optional (Production Scaling):** `SERPER_API_KEY`, `APIFY_API_TOKEN`

---

## Quick Start

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install package and dev dependencies
pip install -e ".[dev]"

# 3. Configure environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 4. Run locally with ADK Web UI or CLI
adk web
# or
adk run signal_scout
```

### Example Prompts
- `"Analyze https://www.youtube.com/watch?v=... and search for related AI agent trends."`
- `"Research developer sentiment around Google ADK and summarize key hooks."`

---

## Project Structure

```text
signal-scout/
├── signal_scout/
│   ├── __init__.py       # Exports agent module for ADK discovery
│   ├── agent.py          # Parallel collectors + synthesizer pipeline
│   └── tools.py          # trafilatura, youtube-transcript-api, DuckDuckGo tools
├── tests/
│   └── test_tools.py     # Unit tests (mocked HTTP, trafilatura, DDGS)
├── docs/
│   ├── architecture.md   # Pipeline topology & tool contracts
│   ├── context.md        # Runtime & local commands
│   └── progress.md       # Sprint checklist
├── .env.example
└── pyproject.toml
```

---

## Testing & Linting

```bash
.venv/bin/pytest -v
.venv/bin/ruff check .
```

---

## Security & Scraping Compliance

- **Untrusted Data:** All scraped web pages, transcripts, and search snippets are treated strictly as untrusted data.
- **Compliance:** Uses public HTTP/transcripts and DuckDuckGo search with 10s timeouts and 4,000-char payload limits; never bypasses CAPTCHAs or login walls.

## Documentation

- [Architecture & Tool Contracts](docs/architecture.md)
- [Context & Local Run Guide](docs/context.md)
- [Sprint Progress & Checklist](docs/progress.md)
