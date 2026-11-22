"""Centralized chat model factories. Currently builds Claude models through the Anthropic API."""

import os

from langchain_anthropic import ChatAnthropic


def _required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"{name} is not set. Add it to your .env.dev file before running the agent locally."
        )
    return value


def build_claude_haiku() -> ChatAnthropic:
    """Build a Claude Haiku chat model from ``CLAUDE_HAIKU_MODEL_ID``, ``ANTHROPIC_API_URL`` and ``CLAUDE_API_KEY``.

    The base URL comes from configuration rather than the shell's ``ANTHROPIC_BASE_URL``, so a
    Claude Code gateway set in the shell cannot redirect this key to another provider.

    Raises:
        RuntimeError: If any of the three variables is not set in the environment.
    """
    return ChatAnthropic(
        model=_required_env("CLAUDE_HAIKU_MODEL_ID"),
        api_key=_required_env("CLAUDE_API_KEY"),
        base_url=_required_env("ANTHROPIC_API_URL"),
    )
