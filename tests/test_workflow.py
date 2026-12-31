"""The testing scenarios of the assignment, with scripted models."""

import asyncio
import json

import pytest
from agents import SQLiteSession
from agents.testing import ModelStep, ScriptedModel, assistant_message, function_call

from researchmate import config, render, tools
from researchmate.orchestrator import ResearchMate

from . import fakes

QUESTION = "Compare Django and FastAPI for enterprise applications"
ALL_AGENTS = ["Research Planner Agent", "Web Research Agent", "Research Analyst Agent", "Report Writer Agent", "Email Agent"]


def run(team, question=QUESTION, session_id="s1", **options):
    mate = ResearchMate(team)
    return asyncio.run(mate.run(mate.new_run(question, session_id), **options))


def test_successful_workflow_produces_all_outputs():
    team, _ = fakes.team()
    state = run(team)
    assert state.log.status == "success", state.log.events
    assert list(dict.fromkeys(s.agent for s in state.log.steps)) == ALL_AGENTS
    names = {p.name for p in state.log.folder.iterdir()}
    assert names == {"1_plan.json", "2_findings.json", "3_analysis.json", "4_report.md", "5_email_preview.md", "app.log", "trace.json"}


@pytest.mark.parametrize("question", [
    "What are the latest trends in generative AI?",
    "Compare cloud platforms for deploying AI applications",
    "كيف تغير وكلاء الذكاء الاصطناعي تطوير البرمجيات؟",
])
def test_three_different_questions(question):
    team, _ = fakes.team()
    state = run(team, question)
    assert state.log.status == "success"
    if config.reply_language(question) == "Arabic":
        assert "## المراجع" in state.report_markdown


def test_research_tasks_run_in_parallel():
    team, _ = fakes.team(researcher=fakes.researcher_model(delay=0.3))
    state = run(team)
    searches = [s for s in state.log.steps if s.agent == "Web Research Agent"]
    assert len(searches) == 3
    assert max(s.started_at for s in searches) < min(s.ended_at for s in searches)


def test_one_failed_search_does_not_stop_the_run():
    team, models = fakes.team(researcher=fakes.researcher_model(fail="Ecosystem"))
    state = run(team)
    assert state.log.status == "success"
    assert [r.status for r in state.results] == ["success", "failed", "success"]
    failed = [s for s in state.log.steps if s.status == "failed"]
    assert len(failed) == 2 and "search service unavailable" in failed[0].error  # tried twice
    assert "FAILED" in str(models["analyst"].last_call.input)
    assert "could not be researched" in state.report_markdown and "Ecosystem" in state.report_markdown


def test_simulated_failure_for_the_demonstration():
    team, _ = fakes.team()
    state = run(team, fail_first_search=True)
    assert state.log.status == "success" and state.results[0].status == "failed"


def test_no_sources_means_no_report():
    team, models = fakes.team(researcher=fakes.researcher_model(fail="all"))
    state = run(team)
    assert state.log.status == "failed" and "no usable sources" in state.log.error
    assert models["writer"].first_call is None and not state.report_markdown
    assert (state.log.folder / "trace.json").exists()


@pytest.mark.parametrize("question", ["", "   ", "hi", "?????????????", "x" * 501, None])
def test_bad_question_is_refused_before_any_model_call(question):
    team, models = fakes.team()
    state = run(team, question or "")
    assert state.log.status == "refused" and state.log.error
    assert models["planner"].first_call is None


def test_sdk_guardrail_also_blocks_the_planner():
    from agents import InputGuardrailTripwireTriggered, Runner

    team, models = fakes.team()
    state = ResearchMate(team).new_run("", "s1")
    with pytest.raises(InputGuardrailTripwireTriggered):
        asyncio.run(Runner.run(team.planner, "x", context=state))
    assert models["planner"].first_call is None


def test_planner_can_refuse():
    refused = fakes.plan([], can_research=False, refusal_reason="This is not a research question.")
    team, _ = fakes.team(planner=ScriptedModel([fakes.answer(refused)]))
    assert run(team).log.status == "refused"


def test_trace_has_every_required_field():
    team, _ = fakes.team()
    state = run(team)
    data = json.loads((state.log.folder / "trace.json").read_text(encoding="utf-8"))
    assert data["run_id"] and data["trace_id"].startswith("trace_") and data["tokens"]["total"] == 7 * 120
    for step in data["steps"]:
        assert step["agent"] and step["input"] and step["output"] and step["status"] == "success"
        assert step["started_at"] and step["ended_at"] and step["duration_seconds"] is not None
        assert step["tokens"]["total"] == 120
    search = next(s for s in data["steps"] if s["agent"] == "Web Research Agent")
    assert search["tool_calls"][0]["name"].startswith("web_search")
    assert "docs.example.com" in search["tool_calls"][0]["result"]
    email = data["steps"][-1]["tool_calls"][0]
    assert email["name"] == "preview_email" and "nothing was sent" in email["result"]


def test_sdk_spans_are_joined_to_the_run():
    team, _ = fakes.team()
    state = run(team)
    agents = {s.name for s in state.log.spans if s.type == "agent"}
    assert set(ALL_AGENTS) <= agents
    assert any(s.type == "function" and s.name == "preview_email" for s in state.log.spans)
    assert any(s.type == "guardrail" for s in state.log.spans)


def test_invented_source_is_not_used():
    team, models = fakes.team(researcher=fakes.researcher_model(invented=True))
    state = run(team)
    assert "Invented fact" not in str(models["analyst"].last_call.input)
    assert "invented.example.com" not in state.report_markdown
    assert all("invented" not in s.url for s in state.book.sources)
    assert "not used" in render.plan_markdown(state)


def test_unsupported_statement_is_marked():
    team, _ = fakes.team()
    text = run(team).report_markdown
    line = next(l for l in text.splitlines() if "Unsupported statement" in l)
    assert "unverified" in line
    supported = next(l for l in text.splitlines() if "Supported statement" in l)
    assert "[[1]](https://docs.example.com" in supported and "[7]" not in supported


def test_report_without_sources_is_written_again_then_refused():
    bad = fakes.answer(fakes.report(ids=(99,)))
    team, _ = fakes.team(writer=ScriptedModel([bad, fakes.answer(fakes.report())]))
    assert run(team).log.status == "success"
    team, _ = fakes.team(writer=ScriptedModel([bad, bad]))
    state = run(team)
    assert state.log.status == "failed" and not state.report_markdown


def test_email_failure_keeps_the_report(monkeypatch):
    team, _ = fakes.team(emailer=ScriptedModel([RuntimeError("down")]))
    state = run(team)
    assert state.log.status == "success" and state.email.status == "preview"

    for name in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "EMAIL_TO"):
        monkeypatch.setattr(config, name, "value-of-setting")
    sent = []
    monkeypatch.setattr(tools, "_send_smtp", lambda subject, body: sent.append(subject))
    team, models = fakes.team(emailer=ScriptedModel([fakes.email_call("send_email")]))
    assert run(team).email.status == "sent" and sent == ["Research report"]
    assert [t.name for t in models["emailer"].last_call.tools] == ["send_email"]

    def refuse(subject, body):
        raise OSError("no connection")

    monkeypatch.setattr(tools, "_send_smtp", refuse)
    team, _ = fakes.team(emailer=ScriptedModel([fakes.email_call("send_email")]))
    assert run(team).email.status == "failed"


def test_session_history_is_kept_across_questions():
    planner = ScriptedModel([fakes.answer(fakes.plan()), fakes.answer(fakes.plan())])
    writer = ScriptedModel([fakes.answer(fakes.report())] * 2)
    analyst = ScriptedModel([fakes.answer(fakes.ANALYSIS)] * 2)
    emailer = ScriptedModel([fakes.email_call()] * 2)
    team, _ = fakes.team(planner=planner, writer=writer, analyst=analyst, emailer=emailer)
    run(team)
    run(team, "And what about the cost of each one?")
    seen = str(planner.last_call.input)
    assert QUESTION in seen and "Report delivered: Django and FastAPI" in seen and "cost" in seen
    other = SQLiteSession("another", config.SESSION_DB)
    assert asyncio.run(other.get_items()) == []


def test_follow_up_uses_the_researcher_as_a_tool():
    statements = [
        {"text": "New fact.", "kind": "fact", "source_url": "https://docs.example.com/other"},
        {"text": "Guess.", "kind": "fact", "source_url": "https://nowhere.example.com"},
        {"text": "You asked before.", "kind": "note", "source_url": ""},
    ]
    follow_up = ScriptedModel([
        ModelStep(output=[function_call("get_saved_research", {}, call_id="c1")]),
        ModelStep(output=[function_call("research_the_web", {"input": "price"}, call_id="c2")]),
        ModelStep(output=[assistant_message(json.dumps({"statements": statements}))]),
    ])
    team, _ = fakes.team(follow_up=follow_up)
    mate = ResearchMate(team)

    async def both():
        first = await mate.run(mate.new_run(QUESTION, "s1"))
        return await mate.ask(mate.new_run("What does it cost?", "s1", "follow-up"), first)

    state = asyncio.run(both())
    assert state.log.status == "success", state.log.events
    calls = state.log.steps[0].tool_calls
    assert [c.name for c in calls] == ["get_saved_research", "research_the_web"]
    assert "Django and FastAPI" in calls[0].result and "docs.example.com/other" in calls[1].result
    text = render.answer_markdown(state)
    assert "[[docs.example.com]]" in text and text.count("unverified") == 1
    assert "Web Research Agent" in {s.name for s in state.log.spans if s.type == "agent"}
    assert QUESTION in str(follow_up.last_call.input)  # the session is shared


def test_secrets_are_never_written(monkeypatch):
    key = "sk-" + "a1B2" * 8
    monkeypatch.setenv("OPENAI_API_KEY", key)
    team, _ = fakes.team(analyst=ScriptedModel([RuntimeError(f"Incorrect API key provided: {key}")]))
    state = run(team, f"Compare Django and FastAPI {key}")
    assert state.log.status == "failed"
    for path in state.log.folder.iterdir():
        assert key not in path.read_text(encoding="utf-8")


def test_unsafe_links_and_html_are_removed():
    from researchmate.guardrails import is_web_url

    assert not is_web_url("javascript:alert(1)") and not is_web_url("https://a.com/) [x](b")
    assert render.plain("<img src=x> [click](http://evil.example)") == "&lt;img src=x&gt; click"


def test_same_page_written_differently_is_one_source():
    from researchmate.guardrails import normalize_url as same

    page = same("https://fastapi.tiangolo.com/features/")
    for other in ("https://fastapi.tiangolo.com//features/", "https://www.fastapi.tiangolo.com/features?h=pydan",
                  "http://fastapi.tiangolo.com/features/?trk=article&utm_source=openai#top"):
        assert same(other) == page
    assert same("https://a.com/?id=1") != same("https://a.com/?id=2")


def test_agents_know_the_date():
    from datetime import date

    team, models = fakes.team()
    run(team)
    for role in ("planner", "researcher", "writer"):
        assert str(date.today().year) in models[role].last_call.system_instructions


def test_citation_marks_of_the_model_are_removed():
    assert render.plain("نص [9، 10، 16]") == "نص" and render.plain("Text [1, 2].") == "Text."


def test_redaction_does_not_change_web_addresses():
    link = "https://www.nist.gov/ai-risk-management-framework-2026"
    assert config.redact(link) == link
    assert "[REDACTED]" in config.redact("key=sk-" + "a1B2" * 8)
