from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    field_validator
)

from app.config import MAX_MESSAGE_LENGTH

BotId = Literal[
    "restaurant",
    "movie",
    "it_helpdesk",
    "credit_card",
    "course_advisor"
]

class Message(BaseModel):

    role: Literal["system", "user", "assistant"]

    content: str = Field(min_length=1)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:

        value = value.strip()

        if not value:

            raise ValueError(
                "Message content cannot be empty"
            )

        return value
class ChatRequest(BaseModel):

    bot_id: BotId

    message: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH
    )

    conversation_id: UUID | None = None

    @field_validator("message", mode="before")
    @classmethod
    def validate_message(cls, value):

        if not isinstance(value, str):

            raise ValueError(
                "Message must be a string"
            )

        value = value.strip()

        if not value:

            raise ValueError(
                "Message cannot be empty"
            )

        if "\x00" in value:

            raise ValueError(
                "Message contains invalid characters"
            )

        return value

class ChatResponse(BaseModel):

    response: str

    model: str

    bot_id: BotId | None = None

    conversation_id: UUID | None = None

    prompt_tokens: int = 0

    completion_tokens: int = 0

    total_tokens: int = 0

class BotResponse(BaseModel):

    id: BotId

    name: str

    description: str