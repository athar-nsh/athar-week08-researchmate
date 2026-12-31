"""The Gradio page. It starts runs and shows their results; it contains no agent logic."""

from __future__ import annotations

import asyncio
import uuid
from datetime import date

import gradio as gr

from . import config, render
from .orchestrator import ResearchMate, RunState
from .theme import header_html
from .trace_view import progress_html, trace_html

EXAMPLES = [
    "Compare Django and FastAPI for enterprise applications.",
    "Research the latest trends in Generative AI.",
    "Compare cloud platforms for deploying AI applications.",
    "كيف تغير وكلاء الذكاء الاصطناعي تطوير البرمجيات؟",
]
EMPTY = "*Your report will appear here.*"
NO_KEY = "The app has no API key yet. Add OPENAI_API_KEY to the .env file, or to the host's secrets, and start it again."

_used: dict[str, int] = {}


def within_daily_limit(kind: str, limit: int) -> bool:
    """Count today's runs. The count is kept in memory and restarts with the app."""
    key = f"{kind}-{date.today()}"
    _used[key] = _used.get(key, 0) + 1
    return _used[key] <= limit


def new_session_id() -> str:
    return uuid.uuid4().hex


def message_html(text: str) -> str:
    return f'<div class="rm-status"><span class="rm-error">{text}</span></div>'


def build_ui(mate: ResearchMate | None = None) -> gr.Blocks:
    ready = mate is not None or config.has_api_key()
    mate = mate or ResearchMate()

    def outputs(state: RunState) -> tuple:
        files = sorted(str(path) for path in state.log.folder.iterdir()) if state.log.folder.exists() else None
        return (
            progress_html(state.log),
            state.report_markdown or EMPTY,
            render.sources_markdown(state),
            render.plan_markdown(state),
            trace_html(state.log),
            render.email_markdown(state),
            files,
            state,
            gr.update(interactive=True),
        )

    async def research(question: str, session_id: str, fail_first: bool):
        waiting = (gr.skip(),) * 7
        if not ready:
            yield message_html(NO_KEY), *waiting, gr.update(interactive=True)
            return
        if not within_daily_limit("research", config.MAX_RUNS_PER_DAY):
            yield message_html("The daily limit of research runs is reached. Please come back tomorrow."), *waiting, gr.skip()
            return
        state = mate.new_run(question or "", session_id)
        work = asyncio.create_task(mate.run(state, fail_first_search=fail_first))
        try:
            while not work.done():
                yield progress_html(state.log), *waiting, gr.update(interactive=False)
                await asyncio.wait({work}, timeout=0.7)
        finally:
            work.cancel()  # does nothing if the run is finished; stops it if the visitor left
        yield outputs(state)

    async def follow_up(question: str, session_id: str, latest: RunState | None, history: list[dict]):
        history = [*(history or []), {"role": "user", "content": question}]
        if not ready:
            yield [*history, {"role": "assistant", "content": NO_KEY}], "", ""
            return
        if not within_daily_limit("follow-up", config.MAX_FOLLOW_UPS_PER_DAY):
            yield [*history, {"role": "assistant", "content": "The daily limit of questions is reached."}], "", ""
            return
        yield history, "", ""
        state = await mate.ask(mate.new_run(question or "", session_id, "follow-up"), latest)
        yield [*history, {"role": "assistant", "content": render.answer_markdown(state)}], "", trace_html(state.log, with_chart=True)

    def reset():
        return "", new_session_id(), "", EMPTY, "No sources yet.", "No plan yet.", "", "No email yet.", None, None, [], ""

    with gr.Blocks(title="ResearchMate") as demo:
        session_id = gr.State(new_session_id)
        latest = gr.State(None)
        gr.HTML(header_html(), elem_id="head")
        question = gr.Textbox(
            elem_id="question", label="Research question", lines=2, max_length=config.MAX_QUESTION_CHARS,
            placeholder="Compare Django and FastAPI for enterprise applications - أو اكتب سؤالك بالعربي",
        )
        with gr.Row():
            start = gr.Button("Start research", variant="primary", scale=3)
            new_session = gr.Button("New session", scale=1)
        gr.Examples(EXAMPLES, question, label="Examples")
        with gr.Accordion("Testing option", open=False):
            fail_first = gr.Checkbox(
                label="Make the first search fail", info="Shows how a run continues when the search tool is unavailable."
            )
        progress = gr.HTML(elem_id="progress")
        with gr.Tabs():
            with gr.Tab("Report"):
                report = gr.Markdown(EMPTY, elem_classes="rm-read")
            with gr.Tab("Sources"):
                sources = gr.Markdown("No sources yet.", elem_classes="rm-read")
            with gr.Tab("Plan and findings"):
                plan = gr.Markdown("No plan yet.", elem_classes="rm-read")
            with gr.Tab("Trace"):
                trace_box = gr.HTML(elem_id="trace")
            with gr.Tab("Email preview"):
                email = gr.Markdown("No email yet.", elem_classes="rm-read")
            with gr.Tab("Ask about the report"):
                chat = gr.Chatbot(show_label=False, height=380, elem_classes="rm-read", placeholder="Questions here keep the history of this session.")
                follow_question = gr.Textbox(
                    elem_id="follow-question", show_label=False, submit_btn=True, max_length=config.MAX_QUESTION_CHARS,
                    placeholder="Ask about the report. New facts are searched on the web.",
                )
                follow_trace = gr.HTML(elem_id="follow-trace")
            with gr.Tab("Files"):
                files = gr.File(label="Plan, findings, analysis, report, email, trace and log of this run", file_count="multiple", interactive=False)

        results = [progress, report, sources, plan, trace_box, email, files, latest, start]
        start.click(research, [question, session_id, fail_first], results, show_progress="hidden", concurrency_limit=3)
        follow_question.submit(
            follow_up, [follow_question, session_id, latest, chat], [chat, follow_question, follow_trace],
            show_progress="hidden", concurrency_limit=3,
        )
        new_session.click(
            reset, None,
            [question, session_id, progress, report, sources, plan, trace_box, email, files, latest, chat, follow_trace],
        )
    return demo
