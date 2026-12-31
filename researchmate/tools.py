"""Tools the agents can call: hosted web search, email, and reading saved research."""

from __future__ import annotations

import asyncio
import smtplib
from email.message import EmailMessage
from typing import Any

from agents import RunContextWrapper, WebSearchTool, function_tool

from . import config
from .schemas import EmailMessageRecord


def web_search_tool() -> WebSearchTool:
    """The web search that OpenAI hosts. It runs on their servers, not in this app."""
    return WebSearchTool(search_context_size="low")


# ---------- Email ----------
def _send_smtp(subject: str, body: str) -> None:
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = config.SMTP_USER, config.EMAIL_TO, subject
    message.set_content(body)
    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=30) as server:
        server.starttls()
        server.login(config.SMTP_USER, config.SMTP_PASSWORD)
        server.send_message(message)


def _compose(ctx: RunContextWrapper[Any], subject: str, summary: str) -> tuple[str, str]:
    """The model writes the subject and the summary. The report is attached by code, unchanged."""
    return " ".join(subject.split()), f"{summary.strip()}\n\n---\n\n{ctx.context.report_markdown}"


@function_tool(is_enabled=lambda ctx, agent: config.email_configured())
async def send_email(ctx: RunContextWrapper[Any], subject: str, summary: str) -> str:
    """Send the finished report by email to the address set by the owner of the app.

    Args:
        subject: A short, specific subject line.
        summary: Three to five sentences that open the email and summarise the report.
    """
    subject, body = _compose(ctx, subject, summary)
    try:
        await asyncio.to_thread(_send_smtp, subject, body)
        status, note = "sent", "The email was sent."
    except (OSError, smtplib.SMTPException) as error:
        status, note = "failed", f"The email could not be sent ({type(error).__name__}). Here is the preview."
    ctx.context.email = EmailMessageRecord(subject=subject, body=body, status=status, note=note)
    return note


@function_tool(is_enabled=lambda ctx, agent: not config.email_configured())
async def preview_email(ctx: RunContextWrapper[Any], subject: str, summary: str) -> str:
    """Prepare the email as a preview. Nothing is sent.

    Args:
        subject: A short, specific subject line.
        summary: Three to five sentences that open the email and summarise the report.
    """
    subject, body = _compose(ctx, subject, summary)
    note = "Preview only. No email account is configured, so nothing was sent."
    ctx.context.email = EmailMessageRecord(subject=subject, body=body, status="preview", note=note)
    return note


# ---------- Saved research ----------
@function_tool
async def get_saved_research(ctx: RunContextWrapper[Any]) -> str:
    """Read the latest report of this session with its numbered sources and what it could not find."""
    return ctx.context.saved_research or "There is no report in this session yet."
