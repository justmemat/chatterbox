"""ChatterBox: a small, web-search-enabled Flet chat application."""

from __future__ import annotations

import asyncio
import re
from datetime import datetime

import flet as ft

from chatterbox.search import SearchError, SearchResult, search_web


WELCOME_MESSAGE = "How can I help you today?"


def _source_markdown(results: list[SearchResult]) -> str:
    if not results:
        return ""
    links = "  \n".join(
        f"{number}. [{result.title}]({result.url})"
        for number, result in enumerate(results, start=1)
    )
    return f"\n\n**Sources**  \n{links}"


def _sentences(text: str) -> list[str]:
    """Split the short prose returned by search without extra dependencies."""
    return [
        sentence.strip(" •-")
        for sentence in re.split(r"(?<=[.!?])\s+|\s+[—–|]\s+", text)
        if sentence.strip(" •-")
    ]


def _direct_answer(question: str, results: list[SearchResult]) -> tuple[str, SearchResult] | None:
    """Select the sentence that actually addresses a short factual question."""
    words = {
        word
        for word in re.findall(r"[a-z0-9]+", question.casefold())
        if word
        not in {
            "a",
            "an",
            "the",
            "is",
            "are",
            "was",
            "were",
            "what",
            "which",
            "who",
        }
    }
    if not words:
        return None

    ranked: list[tuple[int, int, str, SearchResult]] = []
    for result_index, result in enumerate(results):
        for sentence_index, sentence in enumerate(_sentences(result.snippet)):
            lowered = sentence.casefold()
            overlap = sum(word in lowered for word in words)
            # Repeating the subject and predicate is a strong signal that a
            # sentence answers the question rather than merely discussing it.
            score = overlap * 10
            if "capital" in words and re.search(
                r"\b(?:capital of|capital\b.{0,55}\b(?:of|is))\b", lowered
            ):
                score += 35
            if re.search(r"\b(?:is|was|are|were)\b", lowered):
                score += 4
            if len(sentence) <= 220:
                score += 3
            ranked.append((score, -(result_index * 10 + sentence_index), sentence, result))

    if not ranked:
        return None
    score, _position, sentence, result = max(ranked)
    minimum_score = min(len(words), 2) * 10
    return (sentence, result) if score >= minimum_score else None


def build_answer(question: str, results: list[SearchResult]) -> str:
    """Answer factual questions directly and summarize broader requests."""
    useful = [result.snippet.strip() for result in results if result.snippet.strip()]
    if not useful:
        return (
            "I couldn't find a clear answer for that. Try adding a little more "
            "detail to your question."
        )

    broad_request = any(
        phrase in question.casefold()
        for phrase in ("tell me about", "history of", "overview", "explain", "compare")
    )
    if not broad_request:
        direct = _direct_answer(question, results)
        if direct:
            sentence, source = direct
            return sentence + _source_markdown([source])

    answer = "Here's a concise overview:\n\n" + "\n\n".join(
        f"• {snippet}" for snippet in useful[:3]
    )
    return answer + _source_markdown(results[:3])


def chat_bubble(message: str, *, user: bool = False) -> ft.Control:
    """Create one consistently styled chat message."""
    avatar = ft.Container(
        content=ft.Icon(
            ft.Icons.PERSON_ROUNDED if user else ft.Icons.AUTO_AWESOME_ROUNDED,
            color="#FFFFFF" if user else "#17213B",
            size=19,
        ),
        width=38,
        height=38,
        alignment=ft.Alignment.CENTER,
        border_radius=19,
        bgcolor="#6C63FF" if user else "#A8F0D1",
    )
    body = ft.Container(
        content=ft.Markdown(
            message,
            selectable=True,
            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
            on_tap_link=lambda event: event.page.launch_url(event.data),
        ),
        bgcolor="#6C63FF" if user else "#FFFFFF",
        border=ft.Border.all(1, "#E6E9F2") if not user else None,
        border_radius=ft.BorderRadius.only(
            top_left=18,
            top_right=18,
            bottom_left=18 if user else 5,
            bottom_right=5 if user else 18,
        ),
        padding=ft.Padding.symmetric(horizontal=18, vertical=13),
        width=620,
    )
    if user:
        body.content.color = "#FFFFFF"
    return ft.Row(
        [body, avatar] if user else [avatar, body],
        alignment=ft.MainAxisAlignment.END if user else ft.MainAxisAlignment.START,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


async def main(page: ft.Page) -> None:
    page.title = "ChatterBox"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F5F6FA"
    page.padding = 0
    page.fonts = {
        "Inter": "https://fonts.gstatic.com/s/inter/v18/UcCO3FwrK3iLTcviYwY.woff2"
    }
    page.theme = ft.Theme(font_family="Inter", color_scheme_seed="#6C63FF")

    messages = ft.ListView(expand=True, spacing=18, auto_scroll=True, padding=24)
    prompt = ft.TextField(
        hint_text="Ask ChatterBox anything...",
        border=ft.InputBorder.NONE,
        expand=True,
        multiline=True,
        min_lines=1,
        max_lines=4,
        text_size=15,
        autofocus=True,
        shift_enter=True,
    )
    send_button = ft.IconButton(
        icon=ft.Icons.ARROW_UPWARD_ROUNDED,
        icon_color="#FFFFFF",
        bgcolor="#6C63FF",
        tooltip="Send message",
    )
    status = ft.Text("Ready", size=12, color="#737A91")

    async def submit(_event: ft.ControlEvent | None = None) -> None:
        question = (prompt.value or "").strip()
        if not question or send_button.disabled:
            return

        prompt.value = ""
        prompt.disabled = True
        send_button.disabled = True
        status.value = "Searching the web…"
        messages.controls.append(chat_bubble(question, user=True))
        page.update()

        try:
            results = await asyncio.to_thread(search_web, question)
            response = build_answer(question, results)
        except SearchError:
            response = (
                "I couldn't reach web search just now. Please check your internet "
                "connection and try again."
            )
        except Exception:
            response = "Something went wrong while answering. Please try again."

        messages.controls.append(chat_bubble(response))
        prompt.disabled = False
        send_button.disabled = False
        status.value = "Ready"
        prompt.focus()
        page.update()

    prompt.on_submit = submit
    send_button.on_click = submit

    header = ft.Container(
        content=ft.Row(
            [
                ft.Container(
                    content=ft.Icon(ft.Icons.FORUM_ROUNDED, color="#FFFFFF", size=23),
                    bgcolor="#6C63FF",
                    width=44,
                    height=44,
                    border_radius=14,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    [
                        ft.Text("ChatterBox", size=20, weight=ft.FontWeight.BOLD, color="#17213B"),
                        ft.Row(
                            [
                                ft.Container(width=7, height=7, border_radius=4, bgcolor="#26C281"),
                                ft.Text("Online · web search enabled", size=12, color="#737A91"),
                            ],
                            spacing=6,
                        ),
                    ],
                    spacing=1,
                ),
                ft.Container(expand=True),
                ft.Text(datetime.now().strftime("%A, %b %d"), size=12, color="#737A91"),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=28, vertical=18),
        bgcolor="#FFFFFF",
        border=ft.Border.only(bottom=ft.BorderSide(1, "#E6E9F2")),
    )

    composer = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Row([prompt, send_button], vertical_alignment=ft.CrossAxisAlignment.END),
                    bgcolor="#FFFFFF",
                    border=ft.Border.all(1, "#DDE1EC"),
                    border_radius=18,
                    padding=ft.Padding.only(left=18, right=8, top=6, bottom=6),
                    shadow=ft.BoxShadow(blur_radius=22, color="#18000000", offset=ft.Offset(0, 7)),
                ),
                ft.Row(
                    [status, ft.Text("Answers include links to web sources", size=12, color="#9AA0B4")],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
            ],
            spacing=8,
        ),
        padding=ft.Padding.only(left=24, right=24, top=10, bottom=20),
    )

    messages.controls.append(chat_bubble(WELCOME_MESSAGE))
    page.add(
        ft.Column(
            [header, ft.Container(messages, expand=True), composer],
            expand=True,
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )


if __name__ == "__main__":
    ft.run(main)
