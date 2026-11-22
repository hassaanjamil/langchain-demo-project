"""Local tools implemented as @tool-decorated Python functions."""

from datetime import UTC, datetime

from langchain_core.tools import tool


@tool
def get_current_utc_time() -> str:
    """Return the current date and time in UTC, in ISO 8601 format."""
    return datetime.now(UTC).isoformat()
