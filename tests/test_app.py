from main import WELCOME_MESSAGE, build_answer
from chatterbox.search import SearchResult


def test_welcome_message_is_the_requested_question():
    assert WELCOME_MESSAGE == "How can I help you today?"


def test_build_answer_uses_snippets_and_cites_sources():
    results = [
        SearchResult("Example", "https://example.com", "A useful fact."),
        SearchResult("Second", "https://example.org", "More context."),
    ]

    answer = build_answer(results)

    assert "A useful fact." in answer
    assert "[Example](https://example.com)" in answer
    assert "[Second](https://example.org)" in answer


def test_build_answer_handles_empty_results():
    assert "couldn't find a clear answer" in build_answer([])
