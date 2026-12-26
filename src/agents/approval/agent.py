"""Approval agent: Consuming an LLM to handle approval workflows.

Run from the repository root:

    uv run --env-file .env.dev python -m agents.approval.agent "your question"

Traces are sent to Langfuse when LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY are set.
"""

import sys
from pathlib import Path

from deepagents import create_deep_agent

from agents.approval.pydantic.types import AIModel, DateResponseFormat
from llm import build_ai_model
from observability import (
    langfuse_callbacks,
    shutdown_langfuse,
    trace_agent_run,
)
from tools.local_tools import get_current_utc_time
from utils.file import load_data

# ROOT_DIR = Path(__file__).resolve().parents[3] / "docs" / "data"
# # Happening json data object count
# HAPPENING_DATA = load_data(ROOT_DIR / "happenings.json")
# USER_DATA = load_data(ROOT_DIR / "users.json")

# PROMPT_DIR = Path(__file__).parent / "prompts"
# SYSTEM_PROMPT = load_data(PROMPT_DIR / "system_prompt.json")

PROMPTS_DIR = Path(__file__).parent / "prompts"
SYSTEM_PROMPT = load_data(PROMPTS_DIR / "system_prompt.json")["content"]
USER_PROMPT = load_data(PROMPTS_DIR / "user_prompt.json")["content"]

TRACE_NAME = "run-approval-agent"
TRACE_METADATA = {"agent": "approval", "feature": "approval-agent"}


time_converter = {
    "name": "time_converter_agent",
    "description": "Gets the current UTC date and time and returns structured UTC fields.",
    "system_prompt": (
        "Call get_current_utc_time to get the current timestamp. Return its date, "
        "time, and timezone as structured fields. Represent date as YYYY-MM-DD "
        "and time as HH:MM:SS. Do not guess or alter the timestamp; use UTC."
    ),
    "tools": [get_current_utc_time],
    "response_format": DateResponseFormat,
}


def build_approval_agent():
    """Create the approval agent with the configured LLM and its local tools."""
    return create_deep_agent(
        model=build_ai_model(AIModel.CLAUDE),
        system_prompt=SYSTEM_PROMPT,
        response_format=DateResponseFormat,
        subagents=[time_converter],
    )


def ask(question: str) -> str:
    """Send one user question to the approval agent and return its final answer text."""
    with trace_agent_run(
        TRACE_NAME,
        input=question,
        metadata=TRACE_METADATA,
        tags=["approval-agent"],
    ) as observation:
        result = build_approval_agent().invoke(
            {"messages": [{"role": "user", "content": question}]},
            config={
                "callbacks": langfuse_callbacks(),
                "run_name": "approval-agent-graph",
            },
        )

        raw_response = result.get("structured_response")
        if raw_response is None:
            raise RuntimeError(
                "The approval agent did not return structured output from time_converter."
            )
        structured_response = DateResponseFormat.model_validate(raw_response)

        answer = (
            "Current time in UTC: "
            f"{structured_response.date.strftime('%B %d, %Y')} "
            f"{structured_response.time.strftime('%H:%M:%S')}"
        )
        if observation is not None:
            observation.update(output=answer)
        return answer


if __name__ == "__main__":
    try:
        print(ask(" ".join(sys.argv[1:]) or USER_PROMPT))
        # print(PROMPTS_DIR / "system_prompt.txt")
    finally:
        shutdown_langfuse()
