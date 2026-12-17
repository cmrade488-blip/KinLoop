"""Fixed-window rate limiting backed by Redis. Returns the Retry-After seconds when limited."""

from redis.asyncio import Redis


async def hit(redis: Redis, key: str, limit: int, window_seconds: int) -> int | None:
    """Increment the counter for `key`.

    Returns ``None`` while the caller is within the limit, otherwise the number of
    seconds the caller must wait (at least1) before retrying.
    """
    current = await redis.incr(key)
    if current == 1:
        await redis.expire(key, window_seconds)
    if current <= limit:
        return None
    ttl = await redis.ttl(key)
    return ttl if ttl and ttl > 0 else window_seconds
