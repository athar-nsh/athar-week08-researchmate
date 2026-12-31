"""Tracing and logging.

Three views of the same run are kept:
1. Steps: one record for each agent execution (input, output, tools, times, tokens, status, error).
2. Spans: the SDK's own trace, captured by a TracingProcessor and joined to the run by trace ID.
3. app.log: one line for each event, written while the run is going on.
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from agents import add_trace_processor
from agents.tracing import Span, Trace, TracingProcessor
from pydantic import BaseModel

from . import config

logger = logging.getLogger("researchmate")
MAX_TEXT = 20_000


def now() -> datetime:
    return datetime.now(timezone.utc)


def to_text(value: Any) -> str:
    """Any agent input or output as readable text, without secrets."""
    if isinstance(value, BaseModel):
        text = value.model_dump_json(indent=2)
    elif isinstance(value, str):
        text = value
    else:
        text = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    text = config.redact(text)
    return text if len(text) <= MAX_TEXT else text[:MAX_TEXT] + "\n[text shortened in the log]"


class Tokens(BaseModel):
    requests: int = 0
    input: int = 0
    output: int = 0
    total: int = 0

    def add(self, other: Tokens) -> None:
        for name in ("requests", "input", "output", "total"):
            setattr(self, name, getattr(self, name) + getattr(other, name))


class ToolCall(BaseModel):
    name: str
    arguments: str = ""
    result: str = ""


class AgentStep(BaseModel):
    number: int
    agent: str
    task: str
    input: str
    output: str = ""
    status: Literal["running", "success", "failed"] = "running"
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: float | None = None
    tool_calls: list[ToolCall] = []
    tokens: Tokens = Tokens()
    error: str = ""


class SpanRecord(BaseModel):
    span_id: str
    parent_id: str | None
    type: str
    name: str
    started_at: str | None
    ended_at: str | None
    error: str = ""


class RunLog(BaseModel):
    run_id: str
    trace_id: str
    session_id: str
    kind: Literal["research", "follow-up"]
    question: str
    model: str
    status: Literal["running", "success", "failed", "refused"] = "running"
    error: str = ""
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: float | None = None
    tokens: Tokens = Tokens()
    steps: list[AgentStep] = []
    spans: list[SpanRecord] = []
    events: list[str] = []

    @classmethod
    def start(cls, kind: str, question: str, session_id: str, trace_id: str) -> RunLog:
        started = now()
        run = cls(
            run_id=f"{started:%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}",
            trace_id=trace_id,
            session_id=session_id,
            kind=kind,
            question=config.redact(question),
            model=config.MODEL,
            started_at=started,
        )
        _open_runs[trace_id] = run
        run.event("run started", kind=kind, session=session_id, trace=trace_id)
        return run

    @property
    def folder(self) -> Path:
        return config.RUNS_DIR / self.run_id

    def event(self, message: str, level: int = logging.INFO, **fields: Any) -> None:
        details = " ".join(f"{key}={value}" for key, value in fields.items())
        line = " ".join(config.redact(f"{message} {details}").split())
        logger.log(level, "[%s] %s", self.run_id, line)
        line = f"{now().isoformat(timespec='milliseconds')} {logging.getLevelName(level)} [{self.run_id}] {line}"
        self.events.append(line)
        self.folder.mkdir(parents=True, exist_ok=True)
        with (self.folder / "app.log").open("a", encoding="utf-8") as file:
            file.write(line + "\n")

    def begin_step(self, agent: str, task: str, agent_input: str) -> AgentStep:
        step = AgentStep(
            number=len(self.steps) + 1, agent=agent, task=task, input=to_text(agent_input), started_at=now()
        )
        self.steps.append(step)
        self.event("agent started", step=step.number, agent=repr(agent), task=repr(task))
        return step

    def end_step(self, step: AgentStep, status: str, output: Any = "", error: str = "") -> None:
        step.status, step.ended_at = status, now()
        step.duration_seconds = round((step.ended_at - step.started_at).total_seconds(), 2)
        step.output, step.error = to_text(output), config.redact(error)
        self.tokens.add(step.tokens)
        for call in step.tool_calls:
            self.event("tool called", step=step.number, tool=call.name, arguments=call.arguments[:200])
        self.event(
            "agent finished",
            logging.INFO if status == "success" else logging.ERROR,
            step=step.number,
            agent=repr(step.agent),
            status=status,
            seconds=step.duration_seconds,
            tokens=step.tokens.total,
            **({"error": repr(step.error)} if step.error else {}),
        )

    def finish(self, status: str, error: str = "") -> None:
        self.status, self.error, self.ended_at = status, config.redact(error), now()
        self.duration_seconds = round((self.ended_at - self.started_at).total_seconds(), 2)
        self.event("run finished", status=status, seconds=self.duration_seconds, tokens=self.tokens.total)

    def save(self, files: dict[str, str] | None = None) -> None:
        """Write trace.json and the results of the run beside app.log."""
        _open_runs.pop(self.trace_id, None)
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "trace.json").write_text(self.model_dump_json(indent=2), encoding="utf-8")
        for name, content in (files or {}).items():
            (self.folder / name).write_text(config.redact(content), encoding="utf-8")


# ---------- SDK tracing ----------
_open_runs: dict[str, RunLog] = {}


class SpanRecorder(TracingProcessor):
    """Copies every SDK span of our runs into the run log. The SDK still exports the trace to OpenAI."""

    def on_span_end(self, span: Span[Any]) -> None:
        run = _open_runs.get(span.trace_id)
        if run is None:
            return
        data = span.span_data
        run.spans.append(
            SpanRecord(
                span_id=span.span_id,
                parent_id=span.parent_id,
                type=data.type,
                name=getattr(data, "name", None) or getattr(data, "agent_name", None) or data.type,
                started_at=span.started_at,
                ended_at=span.ended_at,
                error=to_text(span.error) if span.error else "",
            )
        )

    def on_span_start(self, span: Span[Any]) -> None: ...
    def on_trace_start(self, trace: Trace) -> None: ...
    def on_trace_end(self, trace: Trace) -> None: ...
    def shutdown(self) -> None: ...
    def force_flush(self) -> None: ...


add_trace_processor(SpanRecorder())
