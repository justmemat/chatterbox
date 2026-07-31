from main import WELCOME_MESSAGE, build_answer
from chatterbox.search import SearchResult


def test_welcome_message_is_the_requested_question():
    assert WELCOME_MESSAGE == "How can I help you today?"


def test_build_answer_uses_snippets_and_cites_sources():
    results = [
        SearchResult("Example", "https://example.com", "A useful fact."),
        SearchResult("Second", "https://example.org", "More context."),
    ]

    answer = build_answer("Tell me about this example", results)

    assert "A useful fact." in answer
    assert "[Example](https://example.com)" in answer
    assert "[Second](https://example.org)" in answer


def test_build_answer_handles_empty_results():
    assert "couldn't find a clear answer" in build_answer("What is it?", [])


def test_factual_question_returns_the_answer_instead_of_a_general_history():
    results = [
        SearchResult(
            "Argentina",
            "https://example.com/argentina",
            "Argentina has a long history. It became independent in 1816.",
        ),
        SearchResult(
            "Buenos Aires",
            "https://example.com/buenos-aires",
            "Buenos Aires is the capital and largest city of Argentina. It is on the Río de la Plata.",
        ),
    ]

    answer = build_answer("What is the capital of Argentina?", results)

    assert answer.startswith("Buenos Aires is the capital and largest city of Argentina.")
    assert "long history" not in answer
    assert "[Buenos Aires](https://example.com/buenos-aires)" in answer
