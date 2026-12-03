import asyncio

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from app.config import (
    MAX_CONVERSATION_TURNS,
    MAX_CONVERSATIONS
)

from app.schemas import Message, BotId

class ConversationNotFoundError(Exception):
    pass

class ConversationLimitError(Exception):
    pass

class ConversationCapacityError(Exception):
    pass

class ConversationBotMismatchError(Exception):
    pass

@dataclass
class Conversation:

    bot_id: BotId

    messages: list[Message]

    lock: asyncio.Lock = field(
        default_factory=asyncio.Lock
    )

class ConversationManager:

    def __init__(self):

        self.conversations: dict[
            UUID, Conversation
        ] = {}

    def create_conversation(
        self,
        bot_id: BotId,
        system_prompt: str
    ) -> UUID:

        if len(self.conversations) >= MAX_CONVERSATIONS:

            raise ConversationCapacityError(
                "Maximum conversation capacity reached"
            )

        conversation_id = uuid4()

        self.conversations[conversation_id] = Conversation(

            bot_id=bot_id,

            messages=[
                Message(
                    role="system",
                    content=system_prompt
                )
            ]
        )

        return conversation_id

    def get_conversation(
        self,
        conversation_id: UUID
    ) -> Conversation:

        conversation = self.conversations.get(
            conversation_id
        )

        if conversation is None:

            raise ConversationNotFoundError(
                "Conversation not found"
            )

        return conversation

    def validate_bot(
        self,
        conversation_id: UUID,
        bot_id: BotId
    ) -> None:

        conversation = self.get_conversation(
            conversation_id
        )

        if conversation.bot_id != bot_id:

            raise ConversationBotMismatchError(
                "Conversation belongs to another chatbot. "
                "Please start a new chat."
            )

    def prepare_messages(
        self,
        conversation_id: UUID,
        user_message: str
    ) -> list[Message]:

        conversation = self.get_conversation(
            conversation_id
        )

        completed_turns = (
            len(conversation.messages) - 1
        ) // 2

        if completed_turns >= MAX_CONVERSATION_TURNS:

            raise ConversationLimitError(
                "Conversation limit reached. "
                "Please start a new chat."
            )

        return [
            *conversation.messages,

            Message(
                role="user",
                content=user_message
            )
        ]

    def save_turn(
        self,
        conversation_id: UUID,
        user_message: str,
        assistant_message: str
    ) -> None:

        conversation = self.get_conversation(
            conversation_id
        )

        new_messages = [

            Message(
                role="user",
                content=user_message
            ),

            Message(
                role="assistant",
                content=assistant_message
            )
        ]

        conversation.messages.extend(new_messages)

    def discard_conversation(
        self,
        conversation_id: UUID
    ) -> None:

        self.conversations.pop(
            conversation_id,
            None
        )

conversation_manager = ConversationManager()