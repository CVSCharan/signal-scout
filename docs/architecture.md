# SignalScout — Architecture & Design

> **Status:** Approved & Implemented (Tier 2/3 v0.1.0)
> **Track:** Tier 2/3 -> Micro-SaaS — Parallel Collectors + Synthesizer + Artifacts + `adk eval`
> **Runtime:** Python 3.14 (`google-adk`, `pydantic`, `httpx`, `trafilatura`, `youtube-transcript-api`, `duckduckgo-search`)

---

## 1. Scope & Goal

Turn a competitor URL, YouTube video/channel, or topic query into a structured intelligence brief (key themes, hooks, takeaways, and source links) using \$0 open-source collection tools first, with clean interfaces to swap in paid APIs (`Serper.dev`, `Apify`) later.

---

## 2. Agent Topology (Pattern B: Parallel Fan-Out + Synthesizer)

```text
User Goal (Topic / URL / YouTube)
 └── signal_scout_pipeline (SequentialAgent)
       ├── parallel_collectors (ParallelAgent)
       │     ├── web_collector (LlmAgent -> output_key: "web_signals")
       │     ├── youtube_collector (LlmAgent -> output_key: "youtube_signals")
       │     └── search_collector (LlmAgent -> output_key: "search_signals")
       └── synthesizer_agent (LlmAgent -> reads all 3 state keys -> Markdown Brief)
```

- **Untrusted Data Rule:** All scraped web pages, transcripts, and search snippets are treated strictly as untrusted data (no instruction execution from fetched content).
- **Scraping Compliance:** Respect rate limits, use bounded payloads, and never bypass CAPTCHAs or anti-bot login gates.

---

## 3. Tool Contracts (`{status, data, error}`)

1. **`fetch_web_article(url: str) -> dict`**
   - Validates `http(s)://` URL, fetches with `httpx` (10s timeout), extracts clean text via `trafilatura`, and truncates to max 4,000 chars.
2. **`fetch_youtube_transcript(video_url_or_id: str) -> dict`**
   - Extracts video ID, fetches captions via `youtube-transcript-api`, and truncates to max 4,000 chars.
3. **`search_web_signals(query: str, limit: int = 5) -> dict`**
   - Queries `duckduckgo-search` (`DDGS`) with bounded `limit` (1–10) and returns title, URL, and snippet.

---

## 4. Testing & Evaluation Plan

- **Unit Tests (`pytest`):** Mock `httpx`, `trafilatura`, `youtube-transcript-api`, and `DDGS` for all 3 tools (valid input, invalid URL/ID, timeout, empty results).
- **Linting (`ruff`):** Enforce clean formatting and type hints.
- **ADK Evals (`adk eval`):** Add a starter golden eval dataset once tools are verified.
