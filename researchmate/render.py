"""Turns the structured results into text: prompts, Markdown and saved files."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .guardrails import is_web_url, normalize_url
from .schemas import Claim

if TYPE_CHECKING:
    from .orchestrator import RunState

LABELS = {
    "English": {
        "summary": "Summary", "introduction": "Introduction", "findings": "Main findings", "conclusion": "Conclusion",
        "gaps": "Limits of this report", "references": "References",
        "unsupported": "(no confirmed source: treat as unverified)",
        "failed": "This topic could not be researched because the search failed:",
        "missing": "Not found or incomplete:", "conflict": "Sources disagree:",
    },
    "Arabic": {
        "summary": "الملخص", "introduction": "المقدمة", "findings": "النتائج الرئيسية", "conclusion": "الخاتمة",
        "gaps": "حدود هذا التقرير", "references": "المراجع",
        "unsupported": "(بدون مصدر مؤكد: معلومة غير متحقق منها)",
        "failed": "تعذر البحث في هذا الموضوع بسبب فشل أداة البحث:",
        "missing": "معلومات غير موجودة أو غير مكتملة:", "conflict": "تعارض بين المصادر:",
    },
}


def plain(text: str) -> str:
    """Model text as one line of plain Markdown: no HTML, links, images or citation marks of its own."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\s*\[\d+(?:\s*[,،]\s*\d+)*\]", "", text)
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\s+", " ", text).strip().lstrip("#>-* ")


def _label(text: str) -> str:
    return re.sub(r"[\[\]]", "", plain(text))


# ---------- Input for the analyst and the writer ----------
def evidence_text(state: RunState) -> str:
    """Only findings with a confirmed source are passed on as evidence."""
    lines = [f"Research question: {state.question}", "", "Findings (source number in brackets):"]
    for result in state.results:
        lines.append(f"\nTask: {result.task.title} - {result.status}")
        lines += [f"- [{f.source_id}] {f.claim}" for f in result.findings if f.source_id]
        lines += [f"- NOT FOUND: {item}" for item in result.not_found]
        if result.error:
            lines.append(f"- FAILED: {result.error}")
    lines += ["", "Sources:"] + [f"[{s.id}] {s.title} - {s.url}" for s in state.book.sources]
    return "\n".join(lines)


# ---------- Report ----------
def report_markdown(state: RunState) -> str:
    from .config import reply_language

    report, book = state.report, state.book
    label = LABELS[reply_language(state.question)]
    used: set[int] = set()

    def statement(claim: Claim) -> str:
        ids = book.valid_ids(claim.source_ids)
        used.update(ids)
        links = "".join(f" [[{i}]]({book.sources[i - 1].url})" for i in ids)
        return plain(claim.text) + (links or f" *{label['unsupported']}*")

    lines = [f"# {plain(report.title)}", "", f"**{label['summary']}:** {plain(report.summary)}", ""]
    lines += [f"## {label['introduction']}", "", plain(report.introduction), "", f"## {label['findings']}", ""]
    for section in report.main_findings:
        lines += [f"### {plain(section.heading)}", "", *(f"- {statement(c)}" for c in section.claims), ""]
    lines += [f"## {label['conclusion']}", "", *(f"- {statement(c)}" for c in report.conclusion), ""]

    gaps = [f"- {label['failed']} {plain(r.task.title)}" for r in state.results if r.status == "failed"]
    gaps += [f"- {label['conflict']} {plain(text)}" for text in state.analysis.conflicting_information]
    gaps += [f"- {label['missing']} {plain(text)}" for text in state.analysis.missing_information]
    if gaps:
        lines += [f"## {label['gaps']}", "", *gaps, ""]
    lines += [f"## {label['references']}", ""]
    lines += [f"{s.id}. [{_label(s.title)}]({s.url})" for s in book.sources if s.id in used]
    return "\n".join(lines) + "\n"


def sources_markdown(state: RunState) -> str:
    if not state.book.sources:
        return "No sources yet."
    lines = ["Every address below was returned by the web search in this run.", ""]
    for source in state.book.sources:
        count = sum(f.source_id == source.id for r in state.results for f in r.findings)
        host = normalize_url(source.url).split("/")[0]
        lines.append(f"{source.id}. [{_label(source.title)}]({source.url}) ({host}, findings: {count})")
    return "\n".join(lines)


def plan_markdown(state: RunState) -> str:
    if not state.plan:
        return "No plan yet."
    lines = ["### Research plan", "", plain(state.plan.objective), ""]
    for number, task in enumerate(state.plan.tasks, 1):
        lines.append(f"{number}. **{plain(task.title)}**. Search: {plain(task.search_query)}")
        lines += [f"    - {plain(item)}" for item in task.information_needed]
    if state.results:
        lines += ["", "### Collected findings", ""]
    for result in state.results:
        lines += [f"**{plain(result.task.title)}** ({result.status})", ""]
        if result.error:
            lines.append(f"- Error: {plain(result.error)}")
        for finding in result.findings:
            if finding.source_id:
                lines.append(f"- {plain(finding.claim)} [[{finding.source_id}]]({finding.source_url})")
            else:
                lines.append(f"- {plain(finding.claim)} *(not used: the search did not return this source)*")
        lines += [f"- Not found: {plain(item)}" for item in result.not_found] + [""]
    if state.analysis:
        lines += ["### Analysis", ""]
        for title, claims in (
            ("Important points", state.analysis.key_points), ("Similarities", state.analysis.similarities),
            ("Differences", state.analysis.differences), ("Trends", state.analysis.trends),
        ):
            if claims:
                lines += [f"**{title}**", ""]
                for claim in claims:
                    ids = state.book.valid_ids(claim.source_ids)
                    links = "".join(f" [[{i}]]({state.book.sources[i - 1].url})" for i in ids)
                    lines.append(f"- {plain(claim.text)}{links or ' *(no confirmed source)*'}")
                lines.append("")
        for title, items in (
            ("Conflicting information", state.analysis.conflicting_information),
            ("Missing information", state.analysis.missing_information),
        ):
            if items:
                lines += [f"**{title}**", "", *(f"- {plain(item)}" for item in items), ""]
    return "\n".join(lines)


def email_markdown(state: RunState) -> str:
    if not state.email:
        return "No email yet."
    return f"*{state.email.note}*\n\n**Subject:** {plain(state.email.subject)}\n\n{state.email.body}"


# ---------- Follow-up ----------
def saved_research_text(state: RunState) -> str:
    sources = "\n".join(f"[{s.id}] {s.title} - {s.url}" for s in state.book.sources)
    return f"Question: {state.question}\n\n{state.report_markdown}\n\nAll sources:\n{sources}"


def answer_markdown(state: RunState) -> str:
    from .config import reply_language

    if state.answer is None:
        return state.log.error or "No answer."
    known = {normalize_url(url) for url in state.retrieved_urls}
    label = LABELS[reply_language(state.question)]["unsupported"]
    lines = []
    for item in state.answer.statements:
        text = plain(item.text)
        if is_web_url(item.source_url) and normalize_url(item.source_url) in known:
            text += f" [[{normalize_url(item.source_url).split('/')[0]}]]({item.source_url})"
        elif item.kind == "fact":
            text += f" *{label}*"
        lines.append(text)
    return "\n\n".join(lines) or "No answer."


# ---------- Files of one run ----------
def output_files(state: RunState) -> dict[str, str]:
    files: dict[str, str] = {}
    if state.plan:
        files["1_plan.json"] = state.plan.model_dump_json(indent=2)
    if state.results:
        files["2_findings.json"] = "[\n" + ",\n".join(r.model_dump_json(indent=2) for r in state.results) + "\n]"
    if state.analysis:
        files["3_analysis.json"] = state.analysis.model_dump_json(indent=2)
    if state.report_markdown:
        files["4_report.md"] = state.report_markdown
    if state.email:
        files["5_email_preview.md"] = f"Status: {state.email.status}\n\nSubject: {state.email.subject}\n\n{state.email.body}"
    return files
