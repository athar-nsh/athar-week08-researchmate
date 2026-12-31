# Demonstration: architecture and orchestration

This walk-through follows one real run: *Compare Django and FastAPI for enterprise applications*. Its files are in [`examples/1_django_fastapi`](../examples/1_django_fastapi).

## 1. The question is checked first

An empty question stops before any model is called, so it costs nothing.

![Empty question](screenshots/01_empty_question.png)

## 2. One agent plans, several agents search together

The planner returns a `ResearchPlan`. The code starts one Web Research Agent for each task with `asyncio.gather`. Bars that overlap ran at the same time.

![Parallel research](screenshots/02_parallel_research.png)

## 3. The analysis and the report run in sequence

The analyst waits for all searches, and the writer waits for the analyst. The agents exchange Pydantic objects. Links and references are added by code.

![Report](screenshots/03_report.png)
![Sources](screenshots/04_sources.png)
![Plan, findings and analysis](screenshots/05_plan_findings_analysis.png)

## 4. Every step can be inspected

Each step shows its status, time and tokens. Opening a step shows its input, tool calls, tool results and output. The SDK spans and the application log are below the steps.

![Trace](screenshots/06_trace.png)
![Web search inside the trace](screenshots/07_trace_web_search.png)

## 5. The email is a preview

No email account is configured, so only the `preview_email` tool is enabled and nothing is sent.

![Email preview](screenshots/08_email_preview.png)

## 6. A second kind of orchestration: an agent as a tool

The first follow-up question was answered from the saved report. The second needed a new fact, so the Follow-up Agent called the Web Research Agent as a tool. Both questions belong to the same `SQLiteSession`.

![Follow-up questions](screenshots/09_follow_up_session.png)

## 7. A search fails

The first search was made to fail with the testing option. It was tried twice, the other searches continued, and the report names the topic that is missing.

![Tool failure](screenshots/10_tool_failure.png)
