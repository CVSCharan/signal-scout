# SignalScout — Context & Resume Guide

> **Last Updated:** 2026-12-11
> **Current Phase:** Implemented & Unit-Tested — Ready for `.env` + `adk web`

---

## 1. Environment & Stack

- **Language / Runtime:** Python 3.14 (`/opt/homebrew/bin/python3`)
- **Framework:** `google-adk`
- **Dependencies (installed):** `google-adk` (`2.16.1`), `pydantic`, `httpx`, `trafilatura`, `youtube-transcript-api`, `duckduckgo-search`, `python-dotenv`, `pytest`, `ruff`
- **Virtual Env:** `.venv/` inside `signal-scout/` (active)

## 2. Environment Variables

See `.env.example`:
- `GEMINI_API_KEY` *(required for live `adk run` / `adk web`)*
- `SIGNALSCOUT_MODEL` *(optional — defaults to `gemini-2.5-flash`)*

## 3. Entrypoints & Commands

Run from `signal-scout/`:
- `.venv/bin/pytest` — Unit tests for collector tools (7/7 passing)
- `.venv/bin/ruff check .` — Linting (passing)
- `.venv/bin/adk web` — Visual trace & state inspector (requires `GEMINI_API_KEY` in `.env`)
