"""Langfuse observability helpers for LangChain and LangGraph runs.

Tracing is enabled when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set. Without them, the helpers return no callbacks so runs still work.
"""

import os

from langfuse import get_client
from langfuse.langchain import CallbackHandler


def _langfuse_configured() -> bool:
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))


def langfuse_callbacks() -> list[CallbackHandler]:
    """Return the callbacks to pass as `config={"callbacks": ...}` to a LangChain or LangGraph invoke."""
    if not _langfuse_configured():
        return []
    return [CallbackHandler()]


def shutdown_langfuse() -> None:
    """Flush queued traces before a short-lived process exits."""
    if _langfuse_configured():
        get_client().shutdown()
