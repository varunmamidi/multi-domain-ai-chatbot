from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import logging

from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import FastAPI, HTTPException

from groq import (
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APITimeoutError,
    APIStatusError
)

from app.config import APP_NAME, BASE_DIR

from app.schemas import (
    ChatRequest,
    ChatResponse,
    BotResponse
)

from app.llm_service import (
    client,
    generate_response,
    LLMTimeoutError,
    InvalidLLMResponseError
)

from app.prompt_manager import (
    prompt_manager,
    BotNotFoundError
)

from app.conversation_manager import (
    conversation_manager,
    ConversationNotFoundError,
    ConversationLimitError,
    ConversationCapacityError,
    ConversationBotMismatchError
)

logger = logging.getLogger("uvicorn.error")

@asynccontextmanager
async def lifespan(app: FastAPI):

    try:

        prompt_manager.load_prompts()

        logger.info(
            "All chatbot prompts loaded successfully"
        )

        yield

    finally:

        await client.close()

app = FastAPI(
    title=APP_NAME,
    version="1.0.0",
    description="Multi-Domain AI Chatbot",
    lifespan=lifespan
)

app.mount(
    "/static",
    StaticFiles(
        directory=BASE_DIR / "static"
    ),
    name="static"
)


@app.get("/")
async def home():

    return FileResponse(
        BASE_DIR / "templates" / "index.html"
    )

@app.get("/health")
async def health_check():

    return {
        "status": "healthy"
    }

@app.get("/bots", response_model=list[BotResponse])
async def get_bots():

    return prompt_manager.get_available_bots()

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    conversation_id = request.conversation_id

    is_new_conversation = conversation_id is None

    turn_saved = False

    try:

        if is_new_conversation:

            system_prompt = prompt_manager.get_prompt(
                request.bot_id
            )

            conversation_id = (
                conversation_manager.create_conversation(
                    bot_id=request.bot_id,
                    system_prompt=system_prompt
                )
            )

        conversation = (
            conversation_manager.get_conversation(
                conversation_id
            )
        )

        async with conversation.lock:

            conversation_manager.validate_bot(
                conversation_id,
                request.bot_id
            )

            messages = (
                conversation_manager.prepare_messages(
                    conversation_id,
                    request.message
                )
            )

            result = await generate_response(messages)

            conversation_manager.save_turn(
                conversation_id,
                request.message,
                result.response
            )

            turn_saved = True

            result.conversation_id = conversation_id

            result.bot_id = request.bot_id

            return result

    except BotNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Chatbot not found."
        )
   
    except ConversationNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found. Start a new chat."
        )

    except ConversationBotMismatchError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except ConversationLimitError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except ConversationCapacityError:

        raise HTTPException(
            status_code=503,
            detail="Conversation storage capacity reached."
        )

    except AuthenticationError:

        logger.error("Groq authentication failed")

        raise HTTPException(
            status_code=503,
            detail="AI service authentication failed."
        )

    except RateLimitError as error:

        logger.warning(
        "Groq rate limit reached"
    )

        retry_after = error.response.headers.get(
        "retry-after"
    )

        headers = {}

        if retry_after:
            headers["Retry-After"] = retry_after

        raise HTTPException(

        status_code=429,

        detail=(
            "The AI service request limit has been "
            "reached. Please try again later."
        ),

        headers=headers
    )

    except APITimeoutError:

        logger.error("Groq request timed out")

        raise HTTPException(
            status_code=504,
            detail="AI service request timed out."
        )

    except APIConnectionError:

        logger.error("Groq connection failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the AI service."
        )

    except APIStatusError as error:

        logger.error(
            "Groq API error: status=%s, type=%s, code=%s",
            error.status_code,
            type(error).__name__,
            getattr(error, "code", None)
        )

        raise HTTPException(
            status_code=502,
            detail="AI provider returned an error."
        )
    except InvalidLLMResponseError as error:
    
            logger.warning(
            "Invalid LLM response: %s",
            str(error)
        )
    
            raise HTTPException(
            status_code=502,
            detail=(
                "The AI assistant returned an invalid "
                "response. Please try again."
            )
        )
    except RuntimeError as error:

        logger.error(
            "LLM runtime error: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="AI service returned an invalid response."
        )

    except ValueError:

        logger.error("Invalid internal conversation structure")

        raise HTTPException(
            status_code=500,
            detail="Invalid internal conversation structure."
        )
    except LLMTimeoutError:

        logger.warning(
            "Overall LLM operation timed out"
        )

        raise HTTPException(
            status_code=504,
            detail=(
            "The AI assistant is taking too long "
            "to respond. Please try again."
         )
        )
    except Exception as error:

        logger.error(
        "Unexpected chatbot error: %s",
        type(error).__name__
    )

        raise HTTPException(
        status_code=500,
        detail=(
            "An unexpected error occurred. "
            "Please try again later."
        )
    )
    
    finally:

        if (
            is_new_conversation
            and not turn_saved
            and conversation_id is not None
        ):

            conversation_manager.discard_conversation(
                conversation_id
            )

@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: UUID):

    try:

        conversation = (
            conversation_manager.get_conversation(
                conversation_id
            )
        )

        async with conversation.lock:

            conversation_manager.get_conversation(
                conversation_id
            )

            conversation_manager.discard_conversation(
                conversation_id
            )

        return {
            "message": "Conversation cleared successfully"
        }

    except ConversationNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )