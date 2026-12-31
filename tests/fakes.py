"""Scripted agents for the tests. No key, no network, no cost."""

from __future__ import annotations

import asyncio
import json

from agents import Usage
from agents.testing import ModelStep, ScriptedModel, assistant_message, function_call
from openai.types.responses import ResponseFunctionWebSearch

from researchmate.team import build_team

TASKS = ["Performance", "Ecosystem", "Learning curve"]


def usage() -> Usage:
    return Usage(requests=1, input_tokens=100, output_tokens=20, total_tokens=120)


def answer(data: dict) -> ModelStep:
    return ModelStep(output=[assistant_message(json.dumps(data))], usage=usage())


def plan(titles=TASKS, **changes) -> dict:
    data = {
        "can_research": True, "refusal_reason": "", "objective": "Compare Django and FastAPI",
        "tasks": [{"title": t, "search_query": f"{t} query", "information_needed": [f"{t} facts"]} for t in titles],
    }
    return data | changes


def web_search(urls: list[str]) -> ResponseFunctionWebSearch:
    return ResponseFunctionWebSearch.model_validate({
        "id": "ws_1", "type": "web_search_call", "status": "completed",
        "action": {"type": "search", "query": "q", "sources": [{"type": "url", "url": u} for u in urls]},
    })


def finding(url: str, claim: str = "A fact.") -> dict:
    return {"claim": claim, "source_url": url, "source_title": "A page"}


def search_step(call, invented: bool = False) -> ModelStep:
    """One hosted search: the page it returned, and the finding that cites it."""
    text = str(call.input)
    title = next((t for t in TASKS if f"Task: {t}" in text), "other")
    url = f"https://docs.example.com/{title.replace(' ', '-').lower()}"
    found = [finding(url + "?utm_source=openai", f"{title} fact.")]
    if invented:
        found.append(finding("https://invented.example.com/page", "Invented fact."))
    data = {"findings": found, "not_found": []}
    return ModelStep(output=[web_search([url]), assistant_message(json.dumps(data))], usage=usage())


def researcher_model(count: int = 12, delay: float = 0.0, invented: bool = False, fail: str = "") -> ScriptedModel:
    async def respond(call):
        await asyncio.sleep(delay)
        if fail and (fail == "all" or f"Task: {fail}" in str(call.input)):
            return RuntimeError("search service unavailable")
        return search_step(call, invented=invented)

    return ScriptedModel([ModelStep.respond(respond) for _ in range(count)])


ANALYSIS = {
    "key_points": [{"text": "Point.", "source_ids": [1]}], "similarities": [], "trends": [],
    "differences": [{"text": "Difference.", "source_ids": [1, 2]}],
    "conflicting_information": ["Benchmarks differ."], "missing_information": ["Cost data."],
}


def report(ids=(1, 2), extra_ids=(99,)) -> dict:
    return {
        "title": "Django and FastAPI", "summary": "A short summary.", "introduction": "What was asked.",
        "main_findings": [{"heading": "Speed", "claims": [
            {"text": "Supported statement [7].", "source_ids": list(ids)},
            {"text": "Unsupported statement.", "source_ids": list(extra_ids)},
        ]}],
        "conclusion": [{"text": "The answer.", "source_ids": list(ids)}],
    }


def email_call(name: str = "preview_email") -> ModelStep:
    arguments = {"subject": "Research report", "summary": "Three sentences."}
    return ModelStep(output=[function_call(name, arguments, call_id="call_mail")], usage=usage())


def team(**changes):
    models = {
        "planner": ScriptedModel([answer(plan())]), "researcher": researcher_model(),
        "analyst": ScriptedModel([answer(ANALYSIS)]), "writer": ScriptedModel([answer(report())]),
        "emailer": ScriptedModel([email_call()]), "follow_up": ScriptedModel(),
    } | changes
    return build_team(models), models
