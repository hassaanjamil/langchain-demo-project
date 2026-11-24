from pydantic import BaseModel, Field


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


class DateResponseFormat(BaseModel):
    """A pyndantic class object to map date response formats to their expected string representations."""

    time: str = Field(description="Current time in UTC formatted as `HH:MM:SS`")
    date: str = Field(description="Current date in UTC formatted as `MMMM DD, YYYY`")
    timezone: str = Field(
        description="Timezone information IANA format, e.g., `UTC` or `America/New_York`"
    )
