"""Langfuse observability helpers for LangChain and LangGraph runs.

Tracing is enabled when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set. Without them, the helpers return no callbacks so runs still work.
"""

import os

from langfuse import get_client
from langfuse.langchain import CallbackHandler


def _langfuse_configured() -> bool:
    """Check if Langfuse is properly configured via environment variables.

    Returns:
        bool: True if both `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set, False otherwise.
    """
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))


def langfuse_callbacks() -> list[CallbackHandler]:
    """Return the callbacks to pass as `config={"callbacks": ...}` to a LangChain or LangGraph invoke.

    Returns:
        list[CallbackHandler]: A list containing the Langfuse callback handler if configured, otherwise an empty list.
    """
    if not _langfuse_configured():
        return []
    return [CallbackHandler()]


def shutdown_langfuse() -> None:
    """Flush queued traces before a short-lived process exits.

    This ensures that any pending telemetry is sent to Langfuse before the process terminates.
    This function should be called at the end of the process lifecycle, especially in short-lived scripts or serverless functions, to guarantee that all traces are properly transmitted to Langfuse.
    
    Note:
        This function is particularly important in environments where the process may terminate abruptly, such as serverless functions or short-lived scripts, to prevent loss of telemetry data.
    """
    if _langfuse_configured():
        get_client().shutdown()
