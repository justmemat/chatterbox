from unittest.mock import Mock, patch

import pytest

from chatterbox.search import SearchError, search_web


@patch("chatterbox.search.DDGS")
def test_search_web_normalizes_results(ddgs):
    ddgs.return_value.text.return_value = [
        {"title": "Example", "href": "https://example.com", "body": "Result text"},
        {"title": "Missing URL", "body": "Ignored"},
    ]

    results = search_web("example question")

    assert len(results) == 1
    assert results[0].title == "Example"
    assert results[0].snippet == "Result text"
    ddgs.return_value.text.assert_called_once_with("example question", max_results=5)


def test_search_web_skips_blank_queries():
    assert search_web("  ") == []


@patch("chatterbox.search.DDGS", side_effect=RuntimeError("offline"))
def test_search_web_wraps_provider_errors(_ddgs):
    with pytest.raises(SearchError):
        search_web("question")
