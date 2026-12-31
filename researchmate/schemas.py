"""Pydantic models. Agents exchange these objects, not free text."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


# ---------- Planner ----------
class ResearchTask(BaseModel):
    title: str = Field(description="Short name of the task")
    search_query: str = Field(description="What to look for on the web")
    information_needed: list[str] = Field(description="The facts this task must collect")


class ResearchPlan(BaseModel):
    can_research: bool = Field(description="False if the request is not a research question or is harmful")
    refusal_reason: str = Field(description="One sentence if can_research is false, otherwise empty")
    objective: str = Field(description="What the user wants to know, in one sentence")
    tasks: list[ResearchTask]


# ---------- Web researcher ----------
class FindingDraft(BaseModel):
    """What the model returns. The app has not checked it yet."""

    claim: str = Field(description="One fact found on the web, in one or two sentences")
    source_url: str = Field(description="The exact URL of the page that states the fact")
    source_title: str = Field(description="The title of that page")


class TaskFindings(BaseModel):
    findings: list[FindingDraft]
    not_found: list[str] = Field(description="Needed information that the search did not find")


# ---------- After the source check ----------
class Source(BaseModel):
    id: int
    title: str
    url: str


class Finding(BaseModel):
    task_title: str
    claim: str
    source_url: str
    source_id: int | None = Field(description="None if the URL was not in the search results")


class TaskResult(BaseModel):
    task: ResearchTask
    status: Literal["success", "failed"]
    findings: list[Finding] = []
    not_found: list[str] = []
    error: str = ""


# ---------- Analyst ----------
class Claim(BaseModel):
    text: str = Field(description="One statement, without citation marks or URLs")
    source_ids: list[int] = Field(description="Numbers of the sources that support it. Empty if none does")


class Analysis(BaseModel):
    key_points: list[Claim]
    similarities: list[Claim]
    differences: list[Claim]
    trends: list[Claim]
    conflicting_information: list[str]
    missing_information: list[str]


# ---------- Writer ----------
class ReportSection(BaseModel):
    heading: str
    claims: list[Claim]


class ResearchReport(BaseModel):
    title: str
    summary: str = Field(description="Two or three sentences for a busy reader")
    introduction: str = Field(description="The question and how the report answers it. No findings here")
    main_findings: list[ReportSection]
    conclusion: list[Claim]


# ---------- Email ----------
class EmailMessageRecord(BaseModel):
    subject: str
    body: str
    status: Literal["preview", "sent", "failed"]
    note: str


# ---------- Follow-up assistant ----------
class FollowUpStatement(BaseModel):
    text: str
    kind: Literal["fact", "note"] = Field(description="fact: about the world. note: about this conversation")
    source_url: str = Field(description="URL that supports a fact. Empty for a note or if there is none")


class FollowUpAnswer(BaseModel):
    statements: list[FollowUpStatement]
