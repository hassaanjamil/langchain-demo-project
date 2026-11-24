"""Approval agent: Consuming an LLM to handle approval workflows.

Run from the repository root:

    uv run --env-file .env.dev python -m agents.approval.agent "your question"

Traces are sent to Langfuse when LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY are set.
"""

import sys
from pathlib import Path

from langchain.agents import create_agent

from agents.approval.pydantic.types import AIModel, DateResponseFormat
from llm import build_ai_model
from observability import langfuse_callbacks, shutdown_langfuse
from tools.local_tools import get_current_utc_time

PROMPTS_DIR = Path(__file__).parent / "prompts"
SYSTEM_PROMPT = (PROMPTS_DIR / "system_prompt.md").read_text(encoding="utf-8")
DEFAULT_QUESTION = (PROMPTS_DIR / "user_prompt.md").read_text(encoding="utf-8")


def build_approval_agent():
    """Create the approval agent with the configured LLM and its local tools."""
    return create_agent(
        model=build_ai_model(AIModel.OPENROUTER),
        tools=[get_current_utc_time],
        system_prompt=SYSTEM_PROMPT,
        response_format=DateResponseFormat,
    )


def ask(question: str) -> str:
    """Send one user question to the approval agent and return its final answer text."""
    result = build_approval_agent().invoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"callbacks": langfuse_callbacks()},
    )
    return result["messages"][-1].text


if __name__ == "__main__":
    try:
        print(ask(" ".join(sys.argv[1:]) or DEFAULT_QUESTION))
    finally:
        shutdown_langfuse()
