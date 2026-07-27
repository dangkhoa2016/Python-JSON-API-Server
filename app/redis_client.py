from __future__ import annotations

import asyncio
import errno
import logging
import time
from typing import Any

import redis.asyncio as aioredis
from redis.asyncio.retry import Retry
from redis.backoff import NoBackoff

logger = logging.getLogger(__name__)

_ERRNO_HINTS: dict[int, str] = {
    errno.ECONNREFUSED: "Is the Redis server running on {host}:{port}?",
    errno.ETIMEDOUT: "Connection timed out - check network or firewall settings.",
    errno.EHOSTUNREACH: "Host is unreachable - check the configured host address.",
    errno.ECONNRESET: "Connection was reset by the peer.",
}


def _root_os_error(exc: BaseException) -> OSError | None:
    """Find the root OSError in an exception chain (cause or context)."""
    seen: set[int] = set()
    current: BaseException | None = exc
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if isinstance(current, OSError):
            return current
        current = current.__cause__ or current.__context__
    return None


def _format_redis_error(exc: BaseException, host: str, port: int) -> str:
    os_error = _root_os_error(exc)
    if os_error is not None and os_error.errno is not None:
        name = errno.errorcode.get(os_error.errno, "UNKNOWN")
        text = os_error.strerror or str(exc)
        message = (
            f"Redis connection failed at {host}:{port}: {text} [errno {os_error.errno} / {name}]"
        )
        hint = _ERRNO_HINTS.get(os_error.errno)
        if hint is not None:
            hint = hint.replace("{host}", str(host)).replace("{port}", str(port))
            message = f"{message}. {hint}"
        return message
    return f"Redis connection failed at {host}:{port}: {exc} [{type(exc).__name__}]"


class RedisClient:
    def __init__(self) -> None:
        self._redis: aioredis.Redis | None = None
        self._connected = False
        self._next_recovery_at = 0.0
        self._local_fallback_enabled = False
        self._external_active = False
        self._switch_lock = asyncio.Lock()

    @property
    def connected(self) -> bool:
        return self._connected and self._redis is not None

    def _endpoint(self) -> tuple[str, int]:
        if self._redis is None:
            return "127.0.0.1", 6379
        kwargs = self._redis.connection_pool.connection_kwargs
        return str(kwargs.get("host", "127.0.0.1")), int(kwargs.get("port", 6379))

    def enable_local_fallback(self) -> None:
        """Enable loopback fallback for an external REDIS_URL on the Modal image."""
        self._local_fallback_enabled = True

    async def _switch_to_local(self) -> None:
        self._external_active = False
        await self.quit()
        logger.warning("External Redis unavailable; switching to local Redis")
        await self._connect()

    async def connect(self, opts: dict[str, Any] | None = None) -> None:
        self._external_active = self._local_fallback_enabled and bool(opts and "url" in opts)
        try:
            await self._connect(opts)
        except ValueError:
            if not self._external_active:
                raise
        if self._external_active and not self.connected:
            await self._switch_to_local()

    async def _connect(self, opts: dict[str, Any] | None = None) -> None:
        if opts and "url" in opts:
            self._redis = aioredis.from_url(
                opts["url"],
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=1,
                retry=Retry(NoBackoff(), 0),
            )
        else:
            connection_options = opts or {}
            self._redis = aioredis.Redis(
                host=connection_options.get("host", "127.0.0.1"),
                port=connection_options.get("port", 6379),
                db=connection_options.get("db", 0),
                password=connection_options.get("password"),
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=1,
                retry=Retry(NoBackoff(), 0),
            )
        try:
            await self.ping()
            self._connected = True
            logger.info("Redis connected")
        except Exception as exc:
            self._connected = False
            host, port = self._endpoint()
            logger.warning(_format_redis_error(exc, host, port))

    async def ping(self) -> bool:
        if not self._redis:
            return False
        return await self._redis.ping()

    async def recover(self) -> None:
        if self.connected or self._redis is None or time.monotonic() < self._next_recovery_at:
            return
        if self._external_active:
            async with self._switch_lock:
                if self._external_active and not self.connected:
                    await self._switch_to_local()
            return
        self._next_recovery_at = time.monotonic() + 5
        client = self._redis
        try:
            ready = await asyncio.wait_for(client.ping(), timeout=1)
            if self._redis is client:
                self._connected = bool(ready)
        except (aioredis.RedisError, TimeoutError):
            pass

    async def eval(
        self,
        script: str,
        numkeys: int,
        *args: Any,
    ) -> Any:
        client = self._redis
        if client is None:
            raise RuntimeError("Redis not connected")
        try:
            return await client.eval(script, numkeys, *args)
        except (aioredis.ConnectionError, aioredis.TimeoutError):
            if self._redis is client:
                self._connected = False
            raise

    async def reconnect(self, opts: dict[str, Any] | None = None) -> None:
        if not self._local_fallback_enabled:
            await self.quit()
            await self.connect(opts)
            return

        async with self._switch_lock:
            candidate = RedisClient()
            try:
                await candidate.connect(opts)
                if not candidate.connected:
                    raise RuntimeError("New Redis endpoint is not reachable")
                self._redis, candidate._redis = candidate._redis, self._redis
                self._connected = True
                self._external_active = bool(opts and "url" in opts)
                self._next_recovery_at = 0.0
            finally:
                # Close the rejected candidate, or the old pool after a successful swap.
                await candidate.quit()

    async def quit(self) -> None:
        if self._redis:
            try:
                await self._redis.aclose()
            except Exception:
                pass
            self._redis = None
            self._connected = False
            logger.info("Redis disconnected")
