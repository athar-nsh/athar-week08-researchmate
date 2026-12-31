"""Settings. Values come from .env locally and from host secrets online."""

from __future__ import annotations

import os
import re
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _int(name: str, default: int) -> int:
    return int(os.getenv(name) or default)


# Model. The key is read by the SDK from OPENAI_API_KEY; it is never stored in this module.
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
REASONING_EFFORT = os.getenv("OPENAI_REASONING_EFFORT") or None

# Research limits. They keep one run small and protect the API budget.
MIN_QUESTION_CHARS = 10
MAX_QUESTION_CHARS = _int("MAX_QUESTION_CHARS", 500)
MAX_TASKS = _int("MAX_TASKS", 4)
MAX_SEARCHES_PER_TASK = _int("MAX_SEARCHES_PER_TASK", 3)
SEARCH_ATTEMPTS = 2
STEP_TIMEOUT_SECONDS = _int("STEP_TIMEOUT_SECONDS", 180)
MAX_RUNS_PER_DAY = _int("MAX_RUNS_PER_DAY", 20)
MAX_FOLLOW_UPS_PER_DAY = _int("MAX_FOLLOW_UPS_PER_DAY", 60)

# Storage
RUNS_DIR = Path(os.getenv("RUNS_DIR") or BASE_DIR / "runs")
SESSION_DB = Path(os.getenv("SESSION_DB") or BASE_DIR / "data" / "sessions.db")

# Email. It is sent only when all four values are present. Otherwise the app shows a preview.
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = _int("SMTP_PORT", 587)
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
EMAIL_TO = os.getenv("EMAIL_TO", "")


def has_api_key() -> bool:
    return bool(os.getenv("OPENAI_API_KEY"))


def email_configured() -> bool:
    return all((SMTP_HOST, SMTP_USER, SMTP_PASSWORD, EMAIL_TO))


def reply_language(text: str) -> str:
    """Arabic if the text is mostly Arabic letters, otherwise English."""
    arabic = len(re.findall(r"[\u0621-\u064A]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return "Arabic" if arabic > latin else "English"


def redact(text: str) -> str:
    """Remove keys and passwords before a text is logged, saved or shown."""
    for secret in (os.getenv("OPENAI_API_KEY"), SMTP_PASSWORD):
        if secret:
            text = text.replace(secret, "[REDACTED]")
    # The look-behind keeps web addresses such as /ai-risk-management-framework unchanged.
    return re.sub(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_\-]{16,}", "[REDACTED]", text)
