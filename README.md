---
title: ResearchMate
emoji: 🔎
colorFrom: indigo
colorTo: purple
sdk: gradio
sdk_version: 6.34.0
python_version: "3.12"
app_file: app.py
license: mit
---

# ResearchMate: Multi-Agent Deep Research Assistant

ResearchMate takes a research question, plans the work, searches the web with several agents at the same time, analyses the findings and writes a report with numbered sources. It is built with Python, the OpenAI Agents SDK, Pydantic and Gradio.

**Live app:** https://nsh-26--noha-researchmate.us-east.modal.run (the first visit can take about 10 seconds)

**Hugging Face page:** https://huggingface.co/spaces/neural-lab-26/researchmate (a static Space that opens the same live app)

## How it works

```mermaid
flowchart TD
    Q[Question] --> G{Question guardrail}
    G -- refused --> X[Message to the user]
    G -- valid --> P[Research Planner Agent]
    P -- ResearchPlan --> W1[Web Research Agent: task 1]
    P -- ResearchPlan --> W2[Web Research Agent: task 2]
    P -- ResearchPlan --> W3[Web Research Agent: task n]
    W1 & W2 & W3 -- TaskFindings --> C{Source check}
    C -- findings with a confirmed URL --> A[Research Analyst Agent]
    A -- Analysis --> R[Report Writer Agent]
    R -- ResearchReport --> S{Source guardrail}
    S -- supported --> E[Email Agent]
    E --> U[Report, sources, trace, email preview]
    U --> F[Follow-up Agent]
    F -. agent as a tool .-> W[Web Research Agent]
```

| Agent | Job | Tool | Output |
|---|---|---|---|
| Research Planner | Splits the question into tasks | none | `ResearchPlan` |
| Web Research | Researches one task | hosted `WebSearchTool` | `TaskFindings` |
| Research Analyst | Similarities, differences, trends, conflicts, gaps | none | `Analysis` |
| Report Writer | Writes the report from the analysis | none | `ResearchReport` |
| Email | Prepares the email | `send_email` or `preview_email` | tool result |
| Follow-up | Answers questions about the report | `get_saved_research`, and the Web Research Agent as a tool | `FollowUpAnswer` |

**Two kinds of orchestration.** The main workflow is controlled by code in `orchestrator.py`: planner, then the search tasks together with `asyncio.gather`, then analyst, writer and email. In the follow-up chat a model decides whether to call the web researcher, which it sees as a tool.

## Code

| File | Contents |
|---|---|
| `researchmate/team.py` | Agent definitions and instructions |
| `researchmate/tools.py` | Web search, email and saved-research tools |
| `researchmate/orchestrator.py` | The workflow, sessions and error handling |
| `researchmate/guardrails.py` | Question check, source check, report guardrail |
| `researchmate/schemas.py` | Pydantic models |
| `researchmate/runlog.py` | Trace, SDK spans and application log |
| `researchmate/render.py`, `trace_view.py` | Report, sources and trace as text and HTML |
| `researchmate/ui.py`, `theme.py` | Gradio page |
| `app.py`, `run_research.py`, `modal_app.py` | Web page, terminal run, Modal deployment |

## Run it

Python 3.12 is recommended.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

On macOS or Linux use `source .venv/bin/activate` and `cp`. Put your key in `.env` as `OPENAI_API_KEY`, then:

```
python app.py
```

Open http://127.0.0.1:7860. To run one question without the page:

```
python run_research.py "Compare Django and FastAPI for enterprise applications"
```

Each run makes several model calls and several paid web searches. `MAX_TASKS`, `MAX_SEARCHES_PER_TASK` and `MAX_RUNS_PER_DAY` in `.env` limit the cost.

## What each run saves

The folder `runs/<run ID>/` holds the plan, findings, analysis, report, email preview, `trace.json` and `app.log`.

`trace.json` has one record for each agent execution: input, output, tool calls and results, start and end time, duration, status, error and tokens. It also has the spans of the OpenAI Agents SDK trace. The same trace is sent to the [OpenAI traces page](https://platform.openai.com/traces) of the account that owns the key. To turn that off, set `OPENAI_AGENTS_DISABLE_TRACING=1`; the SDK spans are then missing from `trace.json` too, but the agent records stay.

## Guardrails

- An empty, very short or very long question is refused before any model is called.
- A finding is used only if the web search really returned its URL. Other findings are listed as "not used".
- References are written by code from the confirmed sources. A model cannot add one.
- A statement without a confirmed source is marked as unverified. If most statements have none, the report is written once more, and then refused.
- A failed search is tried twice. The other tasks continue, and the report says which topic is missing. If every search fails, no report is written.
- Keys and passwords are removed from logs and saved files.

**Limit.** The check proves that the search returned the page. It does not prove that the page says exactly what the statement says, so open the sources before you rely on a report.

## Results

Real runs on 31 December 2026 with `gpt-6-luna` and live web search:

| Question | Result | Time | Tokens | Findings used |
|---|---|---|---|---|
| Compare Django and FastAPI for enterprise applications | Report | 36.4 s | 101,529 | 17 of 17 |
| Research the latest trends in Generative AI | Report | 42.1 s | 114,880 | 19 of 22 |
| كيف تغير وكلاء الذكاء الاصطناعي تطوير البرمجيات؟ | Report in Arabic | 39.8 s | 128,463 | 18 of 20 |
| Compare cloud platforms for deploying AI applications, first search made to fail | Report that names the missing topic | 38.2 s | 79,370 | 12 of 12 |
| Empty question | Refused, no model called | 0 s | 0 | none |

A finding is not used when the search did not return its URL. The complete outputs, traces and logs are in [`examples/`](examples).

![Research tasks running in parallel](docs/screenshots/02_parallel_research.png)

More screenshots and a walk through the architecture: [`docs/DEMO.md`](docs/DEMO.md). Design decisions and known limits: [`NOTES.md`](NOTES.md).

## Tests

```
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests use scripted models, so they need no key and cost nothing. They cover a full run, three different questions, parallel searches, a failed search, an invalid question, a complete trace, session history, the agent as a tool, invented sources and secrets in logs. To see a tool failure in the page, open **Testing option** and select **Make the first search fail**.

## Deployment

- **Modal** (used for the live app): `modal deploy modal_app.py` sends the values of `.env` as a secret.
- **Hugging Face Spaces**: the header of this file configures a Gradio Space. Add `OPENAI_API_KEY` as a Space secret.

Saved sessions and runs stay on the disk of the host. On a free host they are lost when it restarts.

## Author

Dr. Noha Abd El-Kader El-Shoafy, Faculty of Computers and Artificial Intelligence, Matrouh University, Egypt. Code: MIT license.
