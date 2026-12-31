import os

os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "0"
os.environ["OPENAI_API_KEY"] = ""  # the tests must never use a real key

import pytest
from agents import set_trace_processors

from researchmate import config
from researchmate.runlog import SpanRecorder

set_trace_processors([SpanRecorder()])  # keep the SDK trace, export nothing


@pytest.fixture(autouse=True)
def folders(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "RUNS_DIR", tmp_path / "runs")
    monkeypatch.setattr(config, "SESSION_DB", tmp_path / "sessions.db")
    for name in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "EMAIL_TO"):
        monkeypatch.setattr(config, name, "")
