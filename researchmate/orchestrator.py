"""Code-based orchestration: plan, research in parallel, analyse, write, email.

The order is fixed by this file, not chosen by a model. The follow-up assistant is the second
pattern: there a model decides whether to call the web researcher, which it sees as a tool.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any

from agents import (
    Agent,
    AgentsException,
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    Runner,
    SQLiteSession,
    ToolCallItem,
    ToolCallOutputItem,
    gen_trace_id,
    trace,
)

from . import config, render
from .guardrails import InvalidQuestion, SourceBook, is_web_url, normalize_url, validate_question
from .runlog import AgentStep, RunLog, ToolCall, Tokens, to_text
from .schemas import (
    Analysis,
    EmailMessageRecord,
    FollowUpAnswer,
    ResearchPlan,
    ResearchReport,
    ResearchTask,
    TaskFindings,
    TaskResult,
)
from .team import Team, build_team


class ResearchFailed(RuntimeError):
    """The run cannot continue. The message can be shown to the user."""


@dataclass
class RunState:
    """Shared by the steps of one run. The SDK passes it to tools and guardrails, never to a model."""

    question: str
    session_id: str
    log: RunLog
    book: SourceBook = field(default_factory=SourceBook)
    plan: ResearchPlan | None = None
    results: list[TaskResult] = field(default_factory=list)
    analysis: Analysis | None = None
    report: ResearchReport | None = None
    report_markdown: str = ""
    email: EmailMessageRecord | None = None
    saved_research: str = ""
    retrieved_urls: set[str] = field(default_factory=set)
    answer: FollowUpAnswer | None = None


# ---------- Reading an SDK result ----------
def _get(item: Any, name: str) -> Any:
    return item.get(name) if isinstance(item, dict) else getattr(item, name, None)


def search_urls(items: list[Any]) -> set[str]:
    """Every URL that the hosted search really returned, opened or cited."""
    urls: set[str] = set()
    for item in items:
        raw = getattr(item, "raw_item", item)
        if _get(raw, "type") == "web_search_call":
            action = _get(raw, "action")
            urls.update(filter(None, (_get(source, "url") for source in _get(action, "sources") or [])))
            urls.update(filter(None, [_get(action, "url")]))
        for part in _get(raw, "content") or []:
            for note in _get(part, "annotations") or []:
                urls.update(filter(None, [_get(note, "url")]))
    return urls


def tool_calls(items: list[Any]) -> list[ToolCall]:
    """Tool calls with their results, for hosted tools and for our own functions."""
    calls: list[ToolCall] = []
    by_id: dict[str, ToolCall] = {}
    for item in items:
        raw = getattr(item, "raw_item", None)
        if isinstance(item, ToolCallItem) and _get(raw, "type") == "web_search_call":
            action = _get(raw, "action")
            asked = _get(action, "queries") or _get(action, "query") or _get(action, "url") or ""
            sources = sorted(search_urls([raw]))
            result = f"status: {_get(raw, 'status')}, {len(sources)} source URLs\n" + "\n".join(sources)
            calls.append(ToolCall(name=f"web_search ({_get(action, 'type')})", arguments=to_text(asked), result=to_text(result)))
        elif isinstance(item, ToolCallItem):
            call = ToolCall(name=_get(raw, "name") or str(_get(raw, "type")), arguments=to_text(_get(raw, "arguments") or ""))
            by_id[_get(raw, "call_id") or ""] = call
            calls.append(call)
        elif isinstance(item, ToolCallOutputItem):
            call = by_id.get(_get(raw, "call_id") or "")
            if call:
                call.result = to_text(item.output)
    return calls


def _record_usage(step: AgentStep, source: Any) -> None:
    usage = source.context_wrapper.usage
    step.tokens = Tokens(
        requests=usage.requests, input=usage.input_tokens, output=usage.output_tokens, total=usage.total_tokens
    )


def explain(error: BaseException) -> str:
    """A short reason for the log. Provider messages can be long, so only the first line is kept."""
    if isinstance(error, (TimeoutError, asyncio.TimeoutError)):
        return f"Timeout after {config.STEP_TIMEOUT_SECONDS} seconds"
    first_line = (str(error).splitlines() or [""])[0][:300]
    return config.redact(f"{type(error).__name__}: {first_line}".rstrip(": "))


# ---------- Orchestrator ----------
class ResearchMate:
    def __init__(self, team: Team | None = None) -> None:
        self.team = team or build_team()

    def session(self, session_id: str) -> SQLiteSession:
        config.SESSION_DB.parent.mkdir(parents=True, exist_ok=True)
        return SQLiteSession(session_id, config.SESSION_DB)

    def new_run(self, question: str, session_id: str, kind: str = "research") -> RunState:
        return RunState(question, session_id, RunLog.start(kind, question, session_id, gen_trace_id()))

    async def _execute(
        self, state: RunState, agent: Agent, agent_input: str, task: str, session: SQLiteSession | None = None
    ) -> Any:
        """Run one agent with Runner.run and record everything about it."""
        step = state.log.begin_step(agent.name, task, agent_input)
        try:
            async with asyncio.timeout(config.STEP_TIMEOUT_SECONDS):
                result = await Runner.run(agent, agent_input, context=state, session=session, max_turns=6)
        except BaseException as error:
            details = getattr(error, "run_data", None) if isinstance(error, AgentsException) else None
            if details is not None:
                step.tool_calls = tool_calls(details.new_items)
                _record_usage(step, details)
            state.log.end_step(step, "failed", error=explain(error))
            raise
        step.tool_calls = tool_calls(result.new_items)
        _record_usage(step, result)
        state.log.end_step(step, "success", output=result.final_output)
        return result

    # ---------- The research workflow ----------
    async def run(self, state: RunState, fail_first_search: bool = False) -> RunState:
        """Run the whole workflow. Errors end in state.log.status, so the caller always gets a trace."""
        log = state.log
        session = self.session(state.session_id)
        try:
            state.question = validate_question(state.question)
            with trace("ResearchMate", trace_id=log.trace_id, group_id=state.session_id, metadata={"run_id": log.run_id}):
                await self._plan(state, session)
                await self._research(state, fail_first_search)
                await self._analyse(state)
                await self._write(state)
                await self._email(state)
            # The next question of this session can refer to this report.
            await session.add_items([{"role": "assistant", "content": f"Report delivered: {state.report.title}. {state.report.summary}"}])
            log.finish("success")
        except (InvalidQuestion, InputGuardrailTripwireTriggered) as error:
            message = str(error) if isinstance(error, InvalidQuestion) else str(error.guardrail_result.output.output_info)
            log.event("question refused", logging.WARNING, reason=repr(message))
            log.finish("refused", message)
        except ResearchFailed as error:
            log.finish("failed", str(error))
        except asyncio.CancelledError:
            log.finish("failed", "The run was stopped.")
            raise
        except Exception as error:
            logging.getLogger("researchmate").debug("run failed", exc_info=True)
            log.event("unexpected error", logging.ERROR, error=repr(explain(error)))
            log.finish("failed", "The model service did not complete the request. The trace shows where it stopped.")
        finally:
            session.close()
            log.save(render.output_files(state))
        return state

    async def _plan(self, state: RunState, session: SQLiteSession) -> None:
        result = await self._execute(state, self.team.planner, state.question, "Create the research plan", session)
        plan: ResearchPlan = result.final_output
        if not plan.can_research:
            raise InvalidQuestion(plan.refusal_reason or "This is not a research question.")
        plan.tasks = plan.tasks[: config.MAX_TASKS]
        if not plan.tasks:
            raise ResearchFailed("The planner returned no tasks. Please make the question more specific.")
        state.plan = plan

    async def _research(self, state: RunState, fail_first_search: bool) -> None:
        """Run all tasks at the same time. One failed task does not stop the others."""
        state.log.event("parallel research started", tasks=len(state.plan.tasks))
        state.results = list(
            await asyncio.gather(
                *(
                    self._research_task(state, task, simulate_failure=fail_first_search and index == 0)
                    for index, task in enumerate(state.plan.tasks)
                )
            )
        )
        failed = sum(result.status == "failed" for result in state.results)
        state.log.event("parallel research finished", failed=failed, sources=len(state.book.sources))
        if not state.book.sources:
            raise ResearchFailed("The web search returned no usable sources, so no report was written.")

    async def _research_task(self, state: RunState, task: ResearchTask, simulate_failure: bool) -> TaskResult:
        message = f"Task: {task.title}\nSearch query: {task.search_query}\nCollect: " + "; ".join(task.information_needed)
        error = ""
        for attempt in range(1, config.SEARCH_ATTEMPTS + 1):
            try:
                if simulate_failure:
                    step = state.log.begin_step(self.team.researcher.name, f"{task.title} (attempt {attempt})", message)
                    state.log.end_step(step, "failed", error="Simulated failure: the web search tool is unavailable")
                    raise ConnectionError("Simulated failure: the web search tool is unavailable")
                label = task.title if attempt == 1 else f"{task.title} (attempt {attempt})"
                result = await self._execute(state, self.team.researcher, message, label)
            except Exception as caught:
                error = explain(caught)
                continue
            found: TaskFindings = result.final_output
            urls = search_urls(result.new_items)
            findings = [state.book.check(task.title, draft, urls) for draft in found.findings]
            if any(finding.source_id for finding in findings):
                rejected = sum(finding.source_id is None for finding in findings)
                if rejected:
                    state.log.event("findings without a confirmed source", logging.WARNING, task=repr(task.title), count=rejected)
                return TaskResult(task=task, status="success", findings=findings, not_found=found.not_found)
            error = "The search returned no finding with a confirmed source"
            state.log.event("search gave no usable result", logging.WARNING, task=repr(task.title), attempt=attempt)
        return TaskResult(task=task, status="failed", not_found=task.information_needed, error=error)

    async def _analyse(self, state: RunState) -> None:
        result = await self._execute(state, self.team.analyst, render.evidence_text(state), "Analyse the findings")
        state.analysis = result.final_output

    async def _write(self, state: RunState) -> None:
        message = (
            f"Write in: {config.reply_language(state.question)}\n\n{render.evidence_text(state)}\n\n"
            f"Analysis:\n{state.analysis.model_dump_json(indent=2)}"
        )
        try:
            result = await self._execute(state, self.team.writer, message, "Write the report")
        except OutputGuardrailTripwireTriggered:
            state.log.event("report refused by the source guardrail, writing it again", logging.WARNING)
            message += "\n\nYour first draft was refused because most statements had no valid source number. Cite the numbers above."
            try:
                result = await self._execute(state, self.team.writer, message, "Write the report again")
            except OutputGuardrailTripwireTriggered as error:
                raise ResearchFailed("The report was not supported by its sources, so it is not shown.") from error
        state.report = result.final_output
        state.report_markdown = render.report_markdown(state)

    async def _email(self, state: RunState) -> None:
        """The report is ready at this point, so an email problem must not lose it."""
        try:
            await self._execute(state, self.team.emailer, state.report_markdown, "Prepare the email")
        except Exception:
            state.log.event("the email agent failed, using a plain preview", logging.WARNING)
        if state.email is None:
            state.email = EmailMessageRecord(
                subject=state.report.title,
                body=f"{state.report.summary}\n\n---\n\n{state.report_markdown}",
                status="preview",
                note="Preview only. The email agent did not finish, so the app prepared this email.",
            )
        state.log.event("email ready", status=state.email.status)

    # ---------- Follow-up: agent as a tool ----------
    async def ask(self, state: RunState, previous: RunState | None) -> RunState:
        """Answer a question about the report. The model may call the web researcher as a tool."""
        log = state.log
        if previous and previous.report_markdown:
            state.saved_research = render.saved_research_text(previous)
            state.retrieved_urls = {source.url for source in previous.book.sources}

        async def confirmed_findings(result: Any) -> str:
            """Give the assistant only findings whose URL the search returned."""
            urls = {normalize_url(url) for url in search_urls(result.new_items)}
            found: TaskFindings = result.final_output
            kept = [f for f in found.findings if is_web_url(f.source_url) and normalize_url(f.source_url) in urls]
            state.retrieved_urls.update(f.source_url for f in kept)
            return TaskFindings(findings=kept, not_found=found.not_found).model_dump_json(indent=2)

        assistant = self.team.follow_up.clone(
            tools=[
                *self.team.follow_up.tools,
                self.team.researcher.as_tool(
                    tool_name="research_the_web",
                    tool_description="Ask the Web Research Agent to find new facts. Input: one clear research task.",
                    custom_output_extractor=confirmed_findings,
                    max_turns=4,
                ),
            ]
        )
        session = self.session(state.session_id)
        try:
            if not state.question.strip():
                raise InvalidQuestion("Please type a question first.")
            if len(state.question) > config.MAX_QUESTION_CHARS:
                raise InvalidQuestion(f"Please keep the question under {config.MAX_QUESTION_CHARS} characters.")
            with trace("ResearchMate follow-up", trace_id=log.trace_id, group_id=state.session_id, metadata={"run_id": log.run_id}):
                result = await self._execute(state, assistant, state.question, "Answer a follow-up question", session)
            state.answer = result.final_output
            log.finish("success")
        except InvalidQuestion as error:
            log.finish("refused", str(error))
        except Exception as error:
            log.event("unexpected error", logging.ERROR, error=repr(explain(error)))
            log.finish("failed", "The question could not be answered right now. Please try again.")
        finally:
            session.close()
            log.save()
        return state
