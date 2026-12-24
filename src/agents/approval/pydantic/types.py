from datetime import date as Date
from datetime import time as Time
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


# SAMPLE AGENT
class AIModel:
    """Enumeration of supported AI chat models.

    Attributes:
        CLAUDE (str): Identifier for the Claude model.
        OPENAI (str): Identifier for the OpenAI model.
        OPENROUTER (str): Identifier for the OpenRouter model.
    """

    CLAUDE = "claude"
    OPENAI = "openai"
    OPENROUTER = "openrouter"
    OPENAI_ANTHROPIC_CHAT_API = "openai_anthropic_chat_api"


class DateResponseFormat(BaseModel):
    """Structured UTC date and time returned by the time-converter agent."""

    date: Date = Field(description="Current UTC date.")
    time: Time = Field(description="Current UTC time.")
    timezone: Literal["UTC"] = Field(
        description="Timezone of the returned date and time."
    )


# APPROVAL AGENT TYPES


class ResponseEnum(StrEnum):
    """Enumeration of supported agent responses.

    Attributes:
        APPROVED (str): Approved happening.
        RETURNED (str): Returned happening with a reason.
    """

    APPROVED = "approved"
    RETURNED = "returned"


class AgentResponse(BaseModel):
    """Agent response after processing the happening submitted text and images data"""

    status: ResponseEnum = Field(description="Happening status being decided by LLM")
    happening_id: str = Field(description="Happening id")
    user_id: str = Field(description="Happening steward id")
