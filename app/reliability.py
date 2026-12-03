import asyncio
import random
import logging

from typing import Callable, Awaitable, TypeVar

from groq import (
    RateLimitError,
    APIConnectionError,
    APITimeoutError,
    APIStatusError
)

from app.config import (
    MAX_RETRY_ATTEMPTS,
    BASE_RETRY_DELAY,
    MAX_RETRY_DELAY,
    MAX_JITTER
)


logger = logging.getLogger("uvicorn.error")

T = TypeVar("T")


def is_retryable_error(error: Exception) -> bool:

    if isinstance(
        error,
        (
            RateLimitError,
            APIConnectionError,
            APITimeoutError
        )
    ):
        return True

    if isinstance(error, APIStatusError):

        return error.status_code in {
            408,
            500,
            502,
            503,
            504
        }

    return False


def calculate_retry_delay(attempt: int) -> float:

    delay = BASE_RETRY_DELAY * (2 ** attempt)

    delay = min(
        delay,
        MAX_RETRY_DELAY
    )

    jitter = random.uniform(
        0,
        MAX_JITTER
    )

    return min(
        delay + jitter,
        MAX_RETRY_DELAY
    )


async def retry_async(
    operation: Callable[[], Awaitable[T]]
) -> T:

    for attempt in range(MAX_RETRY_ATTEMPTS):

        try:

            return await operation()

        except Exception as error:

            last_attempt = (
                attempt == MAX_RETRY_ATTEMPTS - 1
            )

            if last_attempt or not is_retryable_error(error):

                raise

            delay = calculate_retry_delay(attempt)

            # Respect numeric Retry-After values
            # when supplied by the provider.

            if isinstance(error, APIStatusError):

                retry_after = error.response.headers.get(
                    "retry-after"
                )

                if retry_after:

                    try:

                        provider_delay = float(retry_after)

                        if provider_delay > MAX_RETRY_DELAY:

                            raise error

                        delay = max(
                            delay,
                            provider_delay
                        )

                    except ValueError:

                        # If the header is not a numeric
                        # delay, return the provider error
                        # rather than retrying too early.

                        raise error

            logger.warning(
                "LLM attempt %s failed. "
                "Error=%s. Retrying in %.2f seconds.",
                attempt + 1,
                type(error).__name__,
                delay
            )

            await asyncio.sleep(delay)

    raise RuntimeError("Retry operation did not complete")