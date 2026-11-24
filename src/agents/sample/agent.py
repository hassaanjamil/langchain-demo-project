"""Sample agent: Claude Haiku 5.5 with one local tool, run from the command line.

Run from the repository root:

    uv run --env-file .env.dev python -m agents.sample.agent "your question"

Traces are sent to Langfuse when LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY are set.
"""

import sys
from pathlib import Path

from langchain.agents import create_agent

from agents.sample.types.model import AIModel
from llm import build_ai_model
from observability import langfuse_callbacks, shutdown_langfuse
from tools.local_tools import get_current_utc_time

SYSTEM_PROMPT = Path(__file__).with_name("prompts.md").read_text(encoding="utf-8")
DEFAULT_QUESTION = "What is the current UTC time? Answer in one sentence."


def build_sample_agent():
    """Create the sample agent with Claude Haiku 5.5 and its local tools."""
    return create_agent(
        model=build_ai_model(AIModel.OPENROUTER),
        tools=[get_current_utc_time],
        system_prompt=SYSTEM_PROMPT,
    )


def ask(question: str) -> str:
    """Send one user question to the sample agent and return its final answer text."""
    result = build_sample_agent().invoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"callbacks": langfuse_callbacks()},
    )
    return result["messages"][-1].text


if __name__ == "__main__":
    try:
        print(ask(" ".join(sys.argv[1:]) or DEFAULT_QUESTION))
    finally:
        shutdown_langfuse()
