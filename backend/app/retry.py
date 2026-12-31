import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

from aiogram.exceptions import TelegramNetworkError, TelegramRetryAfter, TelegramServerError

T = TypeVar("T")

RETRYABLE_TELEGRAM_ERRORS = (
    TelegramNetworkError,
    TelegramServerError,
    TelegramRetryAfter,
)


async def retry_async(
    operation: Callable[[], Awaitable[T]],
    *,
    attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    retryable: tuple[type[Exception], ...] = RETRYABLE_TELEGRAM_ERRORS,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> T:
    """Retry only transient Telegram failures with bounded exponential backoff."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if base_delay < 0 or max_delay < 0:
        raise ValueError("retry delays must not be negative")

    for attempt in range(attempts):
        try:
            return await operation()
        except retryable as exc:
            if attempt + 1 >= attempts:
                raise
            retry_after = getattr(exc, "retry_after", None)
            if retry_after is not None:
                # Telegram's 429 retry_after is a server instruction; do not retry early.
                delay = max(0.0, float(retry_after))
            else:
                delay = min(max_delay, base_delay * (2 ** attempt))
            await sleep(delay)

    raise RuntimeError("unreachable retry state")
