"""Checks made by code: the question before a run, and the sources after it."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit

from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, input_guardrail, output_guardrail

from . import config
from .schemas import Finding, FindingDraft, ResearchReport, Source


# Address parts that do not change the page: tracking codes, and "h", the search highlight of documentation sites.
IGNORED_PARAMETERS = {"trk", "gclid", "fbclid", "h"}


class InvalidQuestion(ValueError):
    """The question was refused. The message can be shown to the user."""


# ---------- Question ----------
def validate_question(question: str | None) -> str:
    """Return the clean question, or raise InvalidQuestion."""
    text = re.sub(r"\s+", " ", question or "").strip()
    if not text:
        raise InvalidQuestion("Please type a research question first.")
    if len(text) > config.MAX_QUESTION_CHARS:
        raise InvalidQuestion(
            f"The question has {len(text)} characters. Please keep it under {config.MAX_QUESTION_CHARS}."
        )
    if len(text) < config.MIN_QUESTION_CHARS or len(re.findall(r"[^\W\d_]{2,}", text)) < 2:
        raise InvalidQuestion("Please write a full research question, for example: Compare Django and FastAPI.")
    return text


@input_guardrail(name="question_guardrail", run_in_parallel=False)
async def question_guardrail(ctx: RunContextWrapper[Any], agent: Agent, _input: Any) -> GuardrailFunctionOutput:
    """The same check inside the SDK, so the planner cannot be started with a bad question."""
    try:
        validate_question(ctx.context.question)
    except InvalidQuestion as error:
        return GuardrailFunctionOutput(output_info=str(error), tripwire_triggered=True)
    return GuardrailFunctionOutput(output_info="valid question", tripwire_triggered=False)


# ---------- Sources ----------
def is_web_url(url: str) -> bool:
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.netloc) and not re.search(r"[\s<>\"'()\[\]]", url)


def normalize_url(url: str) -> str:
    """The same page can be written in several ways. Compare one form of it."""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip()
    query = urlencode([
        (k, v) for k, v in parse_qsl(parts.query)
        if not k.lower().startswith("utm_") and k.lower() not in IGNORED_PARAMETERS
    ])
    host = parts.netloc.lower().removeprefix("www.")
    path = re.sub(r"/{2,}", "/", parts.path).rstrip("/")
    return f"{host}{path}" + (f"?{query}" if query else "")


class SourceBook:
    """Numbers the sources of one run. A URL gets a number only if the search tool returned it."""

    def __init__(self) -> None:
        self.sources: list[Source] = []
        self._ids: dict[str, int] = {}

    def check(self, task_title: str, draft: FindingDraft, retrieved_urls: set[str]) -> Finding:
        key = normalize_url(draft.source_url)
        source_id = None
        if is_web_url(draft.source_url) and key in {normalize_url(url) for url in retrieved_urls}:
            if key not in self._ids:
                self._ids[key] = len(self.sources) + 1
                title = draft.source_title.strip() or draft.source_url
                self.sources.append(Source(id=self._ids[key], title=title, url=draft.source_url))
            source_id = self._ids[key]
        return Finding(
            task_title=task_title, claim=draft.claim, source_url=draft.source_url, source_id=source_id
        )

    def valid_ids(self, ids: list[int]) -> list[int]:
        return sorted({i for i in ids if 1 <= i <= len(self.sources)})


@output_guardrail(name="report_sources_guardrail")
async def report_sources_guardrail(
    ctx: RunContextWrapper[Any], agent: Agent, report: ResearchReport
) -> GuardrailFunctionOutput:
    """Refuse a report in which most findings have no real source."""
    book: SourceBook = ctx.context.book
    claims = [claim for section in report.main_findings for claim in section.claims]
    supported = sum(1 for claim in claims if book.valid_ids(claim.source_ids))
    return GuardrailFunctionOutput(
        output_info={"claims": len(claims), "with_valid_source": supported},
        tripwire_triggered=not claims or supported < len(claims) / 2,
    )
