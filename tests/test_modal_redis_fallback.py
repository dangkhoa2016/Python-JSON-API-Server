import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
import redis.asyncio as aioredis

from app.redis_client import RedisClient

EXTERNAL = {"url": "redis://127.0.0.1:16379/0"}


@pytest.fixture
def pools():
    external = AsyncMock()
    local = AsyncMock()
    for pool in (external, local):
        pool.connection_pool = SimpleNamespace(connection_kwargs={})
    with (
        patch("app.redis_client.aioredis.from_url", return_value=external),
        patch("app.redis_client.aioredis.Redis", return_value=local),
    ):
        yield external, local


async def test_cold_start_switches_to_local_if_external_unreachable(pools):
    external, local = pools
    external.ping.side_effect = aioredis.ConnectionError("unreachable")
    client = RedisClient()
    client.enable_local_fallback()

    await client.connect(EXTERNAL)

    assert client.connected
    external.aclose.assert_awaited_once()
    local.ping.assert_awaited_once()


async def test_lost_external_connection_recovers_locally_without_replaying_write(pools):
    external, local = pools
    external.eval.side_effect = aioredis.TimeoutError("uncertain write")
    client = RedisClient()
    client.enable_local_fallback()
    await client.connect(EXTERNAL)

    with pytest.raises(aioredis.TimeoutError):
        await client.eval("script", 0)
    local.eval.assert_not_awaited()

    await client.recover()
    assert client.connected
    await client.eval("script", 0)
    local.eval.assert_awaited_once_with("script", 0)
    external.eval.assert_awaited_once_with("script", 0)


async def test_failed_admin_switch_keeps_active_local_connection(pools):
    external, local = pools
    external.ping.side_effect = aioredis.ConnectionError("unreachable")
    client = RedisClient()
    client.enable_local_fallback()
    await client.connect()

    with pytest.raises(RuntimeError, match="not reachable"):
        await client.reconnect(EXTERNAL)

    assert client.connected
    local.aclose.assert_not_awaited()
    external.aclose.assert_awaited_once()
    await client.eval("script", 0)
    local.eval.assert_awaited_once_with("script", 0)


async def test_valid_admin_switch_selects_new_pool_and_closes_old_one(pools):
    external, local = pools
    client = RedisClient()
    client.enable_local_fallback()
    await client.connect()

    await client.reconnect(EXTERNAL)

    assert client.connected
    local.aclose.assert_awaited_once()
    await client.eval("script", 0)
    external.eval.assert_awaited_once_with("script", 0)


async def test_invalid_saved_url_falls_back_only_in_modal_mode(pools):
    _, local = pools
    with patch("app.redis_client.aioredis.from_url", side_effect=ValueError("invalid URL")):
        with pytest.raises(ValueError, match="invalid URL"):
            await RedisClient().connect(EXTERNAL)

        client = RedisClient()
        client.enable_local_fallback()
        await client.connect(EXTERNAL)

    assert client.connected
    local.ping.assert_awaited_once()


async def test_concurrent_recoveries_switch_only_once(pools):
    external, local = pools
    external.eval.side_effect = aioredis.ConnectionError("lost connection")
    client = RedisClient()
    client.enable_local_fallback()
    await client.connect(EXTERNAL)
    with pytest.raises(aioredis.ConnectionError):
        await client.eval("script", 0)

    async with client._switch_lock:
        tasks = [asyncio.create_task(client.recover()) for _ in range(2)]
        await asyncio.sleep(0)
    await asyncio.gather(*tasks)

    assert client.connected
    external.aclose.assert_awaited_once()
    local.ping.assert_awaited_once()
