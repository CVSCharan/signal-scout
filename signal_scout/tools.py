"""Deterministic collector Function Tools for SignalScout."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import parse_qs, urlparse

import httpx
import trafilatura
from duckduckgo_search import DDGS
from youtube_transcript_api import YouTubeTranscriptApi

HTTP_TIMEOUT_SECONDS = 10.0
MAX_TEXT_CHARS = 4000
_YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def _ok(data: dict[str, Any]) -> dict[str, Any]:
    return {"status": "ok", "data": data, "error": None}


def _err(message: str) -> dict[str, Any]:
    return {"status": "error", "data": None, "error": message}


def _truncate(text: str | None, max_chars: int = MAX_TEXT_CHARS) -> str:
    if not text:
        return ""
    cleaned = text.strip()
    if len(cleaned) <= max_chars:
        return cleaned
    return f"{cleaned[:max_chars]}... [truncated]"


def extract_youtube_video_id(video_url_or_id: str) -> str | None:
    """Extract an 11-character YouTube video ID from a URL or raw ID."""
    candidate = video_url_or_id.strip()
    if _YT_ID_RE.match(candidate):
        return candidate

    parsed = urlparse(candidate)
    host = (parsed.hostname or "").lower()
    if host in {"youtu.be", "www.youtu.be"}:
        vid = parsed.path.lstrip("/").split("/")[0]
        return vid if _YT_ID_RE.match(vid) else None

    if host.endswith("youtube.com"):
        if parsed.path == "/watch":
            vid = parse_qs(parsed.query).get("v", [""])[0]
            return vid if _YT_ID_RE.match(vid) else None
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in {"shorts", "embed", "live"}:
            return parts[1] if _YT_ID_RE.match(parts[1]) else None
    return None


def fetch_web_article(url: str) -> dict[str, Any]:
    """Fetch a web page and extract clean readable text using trafilatura.

    Args:
        url: Public http:// or https:// URL to fetch.

    Returns:
        Structured dictionary with 'status', 'data', and 'error'.
    """
    cleaned_url = url.strip()
    parsed = urlparse(cleaned_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return _err("Invalid URL. Expected an http:// or https:// URL.")

    try:
        with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS, follow_redirects=True) as client:
            resp = client.get(
                cleaned_url,
                headers={"User-Agent": "SignalScout-ADK/0.1 (+https://github.com)"},
            )
    except httpx.TimeoutException:
        return _err(f"Request timed out after {HTTP_TIMEOUT_SECONDS}s.")
    except httpx.HTTPError as exc:
        return _err(f"HTTP request failed: {exc}")

    if resp.status_code >= 400:
        return _err(f"Target URL returned HTTP {resp.status_code}.")

    extracted = trafilatura.extract(resp.text, include_comments=False, include_tables=False)
    if not extracted:
        return _err("Could not extract readable article text from the page.")

    return _ok(
        {
            "url": str(resp.url),
            "content": _truncate(extracted, MAX_TEXT_CHARS),
        }
    )


def fetch_youtube_transcript(video_url_or_id: str) -> dict[str, Any]:
    """Fetch the transcript text for a YouTube video URL or 11-char video ID.

    Args:
        video_url_or_id: YouTube watch/short/youtu.be URL or 11-char video ID.

    Returns:
        Structured dictionary with 'status', 'data', and 'error'.
    """
    video_id = extract_youtube_video_id(video_url_or_id)
    if not video_id:
        return _err("Invalid YouTube URL or 11-character video ID.")

    try:
        if hasattr(YouTubeTranscriptApi, "get_transcript"):
            entries = YouTubeTranscriptApi.get_transcript(video_id)
            text = " ".join(item.get("text", "") for item in entries)
        else:
            api = YouTubeTranscriptApi()
            fetched = api.fetch(video_id)
            text = " ".join(getattr(snippet, "text", "") for snippet in fetched)
    except Exception as exc:  # noqa: BLE001 - surface clean tool error
        return _err(f"Failed to fetch YouTube transcript: {exc}")

    if not text.strip():
        return _err("Transcript was empty for this video.")

    return _ok(
        {
            "video_id": video_id,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "transcript": _truncate(text, MAX_TEXT_CHARS),
        }
    )


def search_web_signals(query: str, limit: int = 5) -> dict[str, Any]:
    """Search the web via DuckDuckGo for recent articles, discussions, or trends.

    Args:
        query: Search query string.
        limit: Maximum number of results to return (1-10, default 5).

    Returns:
        Structured dictionary with 'status', 'data', and 'error'.
    """
    cleaned_query = query.strip()
    if not cleaned_query:
        return _err("Search query must not be empty.")

    bounded_limit = max(1, min(limit, 10))
    try:
        with DDGS() as ddgs:
            raw_results = list(ddgs.text(cleaned_query, max_results=bounded_limit))
    except Exception as exc:  # noqa: BLE001 - surface clean tool error
        return _err(f"Web search failed: {exc}")

    results = [
        {
            "title": item.get("title", ""),
            "url": item.get("href", ""),
            "snippet": _truncate(item.get("body", ""), 400),
        }
        for item in raw_results
    ]
    return _ok({"query": cleaned_query, "count": len(results), "results": results})
