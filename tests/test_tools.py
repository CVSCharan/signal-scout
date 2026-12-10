"""Unit tests for SignalScout collector Function Tools."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import httpx

from signal_scout.tools import (
    extract_youtube_video_id,
    fetch_web_article,
    fetch_youtube_transcript,
    search_web_signals,
)


def test_extract_youtube_video_id_variants() -> None:
    assert extract_youtube_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert extract_youtube_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert extract_youtube_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert extract_youtube_video_id("https://youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert extract_youtube_video_id("https://example.com/video") is None


def test_fetch_web_article_invalid_url() -> None:
    res = fetch_web_article("ftp://example.com/file")
    assert res["status"] == "error"
    assert "http://" in res["error"]


def test_fetch_web_article_timeout() -> None:
    mock_client = MagicMock()
    mock_client.__enter__.return_value.get.side_effect = httpx.TimeoutException("timeout")

    with patch("signal_scout.tools.httpx.Client", return_value=mock_client):
        res = fetch_web_article("https://example.com/post")

    assert res["status"] == "error"
    assert "timed out" in res["error"]


def test_fetch_web_article_success() -> None:
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.url = "https://example.com/post"
    mock_resp.text = "<html><body><p>Clean ADK article</p></body></html>"

    mock_client = MagicMock()
    mock_client.__enter__.return_value.get.return_value = mock_resp

    with (
        patch("signal_scout.tools.httpx.Client", return_value=mock_client),
        patch("signal_scout.tools.trafilatura.extract", return_value="Clean ADK article"),
    ):
        res = fetch_web_article("https://example.com/post")

    assert res["status"] == "ok"
    assert res["data"]["content"] == "Clean ADK article"


def test_fetch_youtube_transcript_invalid_id() -> None:
    res = fetch_youtube_transcript("not-a-youtube-url")
    assert res["status"] == "error"
    assert "Invalid YouTube" in res["error"]


def test_search_web_signals_empty_query() -> None:
    res = search_web_signals("   ")
    assert res["status"] == "error"
    assert "empty" in res["error"]


def test_search_web_signals_success() -> None:
    fake_rows = [
        {"title": "ADK Guide", "href": "https://example.com/adk", "body": "Build agents fast."}
    ]
    mock_ddgs = MagicMock()
    mock_ddgs.__enter__.return_value.text.return_value = fake_rows

    with patch("signal_scout.tools.DDGS", return_value=mock_ddgs):
        res = search_web_signals("google adk", limit=3)

    assert res["status"] == "ok"
    assert res["data"]["count"] == 1
    assert res["data"]["results"][0]["title"] == "ADK Guide"
