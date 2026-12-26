"""Langfuse observability helpers for LangChain and LangGraph runs.

Tracing is enabled when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set. Without
them, the helpers are no-ops so runs still work. Set `LANGFUSE_TRACING_ENVIRONMENT` to
label traces by deployment environment (for example `development`, `staging`, or
`production`).
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from langfuse import Langfuse, propagate_attributes
from langfuse.langchain import CallbackHandler
from langfuse.span_filter import is_default_export_span

# The Anthropic client emits its own `anthropic.messages.create` spans alongside the
# richer LangChain generations, and DeepAgents emits internal middleware spans that are
# not part of the application flow. Keep traces focused on the agent's own steps.
_EXCLUDED_INSTRUMENTATION_SCOPES = frozenset({"com.anthropic.sdk.python"})
_EXCLUDED_SPAN_NAMES = frozenset(
    {
        "PatchToolCallsMiddleware.before_agent",
        "_ParentNotifierMiddleware.after_agent",
    }
)

_client: Langfuse | None = None


def _langfuse_configured() -> bool:
    """Check if Langfuse is configured via environment variables.

    Returns:
        bool: True if both `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set.
    """
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))


def _should_export_span(span: Any) -> bool:
    """Decide which OpenTelemetry spans Langfuse should receive.

    Keeps the SDK's default filter but drops duplicate provider spans and DeepAgents
    middleware internals so the trace tree stays readable.
    """
    if span.name in _EXCLUDED_SPAN_NAMES:
        return False
    scope = span.instrumentation_scope
    if scope is not None and scope.name in _EXCLUDED_INSTRUMENTATION_SCOPES:
        return False
    return is_default_export_span(span)


def get_langfuse_client() -> Langfuse | None:
    """Return the shared Langfuse client, or None when tracing is not configured."""
    global _client
    if not _langfuse_configured():
        return None
    if _client is None:
        _client = Langfuse(
            public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
            secret_key=os.environ["LANGFUSE_SECRET_KEY"],
            base_url=os.getenv("LANGFUSE_BASE_URL") or None,
            environment=os.getenv("LANGFUSE_TRACING_ENVIRONMENT") or None,
            should_export_span=_should_export_span,
        )
    return _client


def langfuse_callbacks() -> list[CallbackHandler]:
    """Return the callbacks to pass as `config={"callbacks": ...}` to a LangChain or LangGraph invoke.

    Returns:
        list[CallbackHandler]: A list containing the Langfuse callback handler if configured, otherwise an empty list.
    """
    if get_langfuse_client() is None:
        return []
    return [CallbackHandler()]


@contextmanager
def trace_agent_run(
    name: str,
    *,
    input: Any = None,
    metadata: dict[str, Any] | None = None,
    tags: list[str] | None = None,
) -> Iterator[Any | None]:
    """Open a root `agent` observation and propagate trace attributes to child runs.

    The observation becomes the trace's root span, so its `name`, `input`, and updated
    `output` define the trace-level name, input, and output in Langfuse. LangChain and
    LangGraph observations created inside this context nest underneath it.

    Args:
        name: Stable, low-cardinality name for the trace/root observation.
        input: User-facing input to record on the root observation.
        metadata: Key-value context to attach to the trace and root observation.
        tags: Small set of labels for filtering traces.

    Yields:
        The root Langfuse observation when tracing is configured, otherwise None.
    """
    client = get_langfuse_client()
    if client is None:
        yield None
        return

    with client.start_as_current_observation(
        as_type="agent",
        name=name,
        input=input,
        metadata=metadata,
    ) as observation:
        with propagate_attributes(
            trace_name=name,
            metadata=metadata,
            tags=tags,
            environment=os.getenv("LANGFUSE_TRACING_ENVIRONMENT") or None,
        ):
            yield observation


def shutdown_langfuse() -> None:
    """Flush queued traces before a short-lived process exits.

    This ensures that any pending telemetry is sent to Langfuse before the process terminates.
    This function should be called at the end of the process lifecycle, especially in short-lived scripts or serverless functions, to guarantee that all traces are properly transmitted to Langfuse.

    Note:
        This function is particularly important in environments where the process may terminate abruptly, such as serverless functions or short-lived scripts, to prevent loss of telemetry data.
    """
    client = get_langfuse_client()
    if client is not None:
        client.flush()
        client.shutdown()
