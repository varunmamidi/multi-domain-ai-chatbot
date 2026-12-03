import asyncio

from groq import AsyncGroq

from app.config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    TEMPERATURE,
    MAX_COMPLETION_TOKENS,
    GROQ_TIMEOUT,
    LLM_TOTAL_TIMEOUT,
    MAX_RESPONSE_LENGTH,
    MAX_CONCURRENT_LLM_REQUESTS
)

from app.schemas import Message, ChatResponse

from app.reliability import retry_async


client = AsyncGroq(

    api_key=GROQ_API_KEY,

    timeout=GROQ_TIMEOUT,

    max_retries=0
)


llm_semaphore = asyncio.Semaphore(
    MAX_CONCURRENT_LLM_REQUESTS
)


class InvalidLLMResponseError(RuntimeError):
    pass


class LLMTimeoutError(Exception):
    pass


async def generate_response(
    messages: list[Message]
) -> ChatResponse:

    api_messages = [

        {
            "role": message.role,
            "content": message.content
        }

        for message in messages
    ]


    async def call_groq():

        return await client.chat.completions.create(

            model=GROQ_MODEL,

            messages=api_messages,

            temperature=TEMPERATURE,

            max_completion_tokens=MAX_COMPLETION_TOKENS
        )


    try:

        async with asyncio.timeout(LLM_TOTAL_TIMEOUT):

            async with llm_semaphore:

                completion = await retry_async(
                    call_groq
                )

    except TimeoutError as error:

        raise LLMTimeoutError(
            "LLM operation exceeded its time limit"
        ) from error


    # Validate the LLM response.

    if not completion.choices:

        raise InvalidLLMResponseError(
            "LLM returned no choices"
        )


    choice = completion.choices[0]

    content = choice.message.content


    if not isinstance(content, str):

        raise InvalidLLMResponseError(
            "LLM returned invalid content"
        )


    content = content.strip()


    if not content:

        raise InvalidLLMResponseError(
            "LLM returned an empty response"
        )


    if len(content) > MAX_RESPONSE_LENGTH:

        raise InvalidLLMResponseError(
            "LLM response exceeds maximum length"
        )


    if choice.finish_reason == "length":

        content += (
            "\n\n[Response reached the model's "
            "output limit.]"
        )


    usage = completion.usage


    return ChatResponse(

        response=content,

        model=completion.model or GROQ_MODEL,

        prompt_tokens=(
            usage.prompt_tokens if usage else 0
        ),

        completion_tokens=(
            usage.completion_tokens if usage else 0
        ),

        total_tokens=(
            usage.total_tokens if usage else 0
        )
    )