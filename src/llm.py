"""Centralized chat model factories. Currently builds Claude models through the Anthropic API."""

import os

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from openai import OpenAI

from agents.approval.pydantic.types import AIModel


def _required_env(name: str) -> str:
    """Retrieve the value of an environment variable, raising an error if it is not set.

    Args:
        name (str): The name of the environment variable to retrieve.
    Returns:
        str: The value of the environment variable.
    Raises:
        RuntimeError: If the environment variable is not set.
    """
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"{name} is not set. Add it to your .env.dev file before running the agent locally."
        )
    return value


def build_claude() -> ChatAnthropic:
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


def build_openrouter() -> ChatOpenAI:
    """Build an OpenRouter chat model from ``OPENROUTER_MODEL``, ``OPENROUTER_BASE_URL`` and ``OPENROUTER_API_KEY``.

    Raises:
        RuntimeError: If any of the three variables is not set in the environment.
    """
    return ChatOpenAI(
        model=_required_env("OPENROUTER_MODEL"),
        base_url=_required_env("OPENROUTER_BASE_URL"),
        api_key=_required_env("OPENROUTER_API_KEY"),
        timeout=120,
        max_retries=5,
    )


def build_openai_anthropic_api_client() -> OpenAI:
    """Build an OpenAI-compatible client for the Anthropic API."""
    return OpenAI(
        api_key=_required_env("CLAUDE_API_KEY"),
        base_url="https://api.anthropic.com/v1/",
    )


def build_ai_model(id: AIModel) -> ChatAnthropic | ChatOpenAI | OpenAI:
    """Choose and build an AI chat model getting the input parameters as a function argument based on the environment configuration.

    Returns:
        ChatAnthropic | ChatOpenAI: The constructed chat model instance.

    Raises:
        RuntimeError: If the required environment variables for the chosen model are not set.
    """
    if id == AIModel.CLAUDE:
        return build_claude()
    elif id == AIModel.OPENROUTER:
        return build_openrouter()
    elif id == AIModel.OPENAI_ANTHROPIC_CHAT_API:
        return build_openai_anthropic_api_client()
    else:
        raise RuntimeError(
            f"Unsupported AI model ID: {id}. Supported models are: "
            f"{AIModel.CLAUDE_HAIKU}, {AIModel.OPENROUTER}, {AIModel.OPENAI_ANTHROPIC_CHAT_API}."
        )
