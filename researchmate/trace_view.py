"""The trace as HTML: a time chart of the agents, then every input, tool call and output."""

from __future__ import annotations

from html import escape

from .runlog import AgentStep, RunLog, now

STATUS = {"running": "Working", "success": "Finished", "failed": "Stopped", "refused": "Not started"}


def _facts(run: RunLog) -> str:
    seconds = run.duration_seconds or (now() - run.started_at).total_seconds()
    tokens = run.tokens
    error = f'<span class="rm-error">{escape(run.error)}</span>' if run.error else ""
    return (
        f'<div class="rm-status">{error}<span>Status <b>{STATUS[run.status]}</b></span>'
        f"<span>Time <b>{seconds:.1f} s</b></span>"
        f"<span>Tokens <b>{tokens.total:,}</b> (in {tokens.input:,}, out {tokens.output:,})</span>"
        f"<span>Model <b>{escape(run.model)}</b></span><span>Run ID <b>{escape(run.run_id)}</b></span></div>"
    )


def _lane(run: RunLog, step: AgentStep, total: float) -> str:
    start = (step.started_at - run.started_at).total_seconds()
    length = ((step.ended_at or now()) - step.started_at).total_seconds()
    kind = step.status if step.status != "success" else ("search" if step.agent == "Web Research Agent" else "")
    left = min(100 * start / total, 99)
    width = min(100 * length / total, 100 - left)
    return (
        f'<div class="rm-lane"><span>{escape(step.agent)}<small>{escape(step.task)}</small></span>'
        f'<div class="rm-track"><div class="rm-bar {kind}" style="left:{left:.2f}%;width:{width:.2f}%"></div></div>'
        f"<time>{length:.1f} s</time></div>"
    )


def progress_html(run: RunLog) -> str:
    """Bars that overlap ran at the same time."""
    total = max(run.duration_seconds or (now() - run.started_at).total_seconds(), 0.1)
    return _facts(run) + '<div class="rm-lanes">' + "".join(_lane(run, s, total) for s in run.steps) + "</div>"


def _block(title: str, text: str) -> str:
    return f"<h4>{escape(title)}</h4><pre>{escape(text)}</pre>" if text else ""


def trace_html(run: RunLog, with_chart: bool = False) -> str:
    parts = []
    for step in run.steps:
        bad = ' class="bad"' if step.status == "failed" else ""
        ended = f"{step.ended_at:%H:%M:%S}" if step.ended_at else "-"
        facts = f"{step.status}, {step.duration_seconds or 0:.1f} s, {step.tokens.total:,} tokens, {step.started_at:%H:%M:%S} to {ended} UTC"
        tools = "".join(
            _block(f"Tool call: {call.name}", f"{call.arguments}\n\nResult:\n{call.result}") for call in step.tool_calls
        )
        parts.append(
            f"<details><summary>{step.number}. {escape(step.agent)}: {escape(step.task)} <em{bad}>({facts})</em></summary>"
            + _block("Error", step.error) + _block("Input", step.input) + tools + _block("Output", step.output) + "</details>"
        )
    spans = "\n".join(
        f"{s.started_at}  {s.type:<10} {s.name}  id={s.span_id} parent={s.parent_id or '-'}{'  ERROR ' + s.error if s.error else ''}"
        for s in sorted(run.spans, key=lambda s: s.started_at or "")
    )
    parts.append(
        f"<details><summary>OpenAI Agents SDK trace <em>({len(run.spans)} spans)</em></summary>"
        + _block("Trace ID", run.trace_id) + _block("Spans", spans) + "</details>"
        + f"<details><summary>Application log <em>({len(run.events)} lines)</em></summary>{_block('app.log', chr(10).join(run.events))}</details>"
    )
    chart = progress_html(run) if with_chart else ""
    return chart + '<div class="rm-steps">' + "".join(parts) + "</div>"
