"""Fixed-window attempt counter that is exact under concurrency.

Counting and starting the window happen in one atomic step, so a counter can never exist without
an expiry, and a window that ends between two steps cannot lose or overwrite attempts.

A success forgives the attempts counted up to and including its own, in its own window only.
Attempts counted later, or in a newer window, stay counted.
"""

import threading
import time
import uuid
from dataclasses import dataclass

from django.core.cache import cache
from django.core.cache.backends.redis import RedisCache

_HIT = """
local total = redis.call('HINCRBY', KEYS[1], 'total', 1)
if redis.call('PTTL', KEYS[1]) < 0 then
  redis.call('HSET', KEYS[1], 'window', ARGV[2])
  redis.call('PEXPIRE', KEYS[1], ARGV[1])
end
local seen = redis.call('HMGET', KEYS[1], 'window', 'forgiven')
return {total, seen[1], tonumber(seen[2] or '0')}
"""
_FORGIVE = """
if redis.call('HGET', KEYS[1], 'window') ~= ARGV[1] then return 0 end
local forgiven = tonumber(redis.call('HGET', KEYS[1], 'forgiven') or '0')
if tonumber(ARGV[2]) > forgiven then redis.call('HSET', KEYS[1], 'forgiven', ARGV[2]) end
return 1
"""
_local = threading.Lock()


@dataclass(frozen=True)
class Attempt:
    key: str
    window: str
    total: int
    count: int  # Attempts in this window that no success has forgiven, including this one.


def _redis():
    """Django's own connection pool for the cache, or None when the cache is not Redis."""
    backend = cache._connections[cache._alias]
    if not isinstance(backend, RedisCache):
        return None
    return backend._cache.get_client(None, write=True)


def hit(key, seconds):
    key = cache.make_key(f"limit:{key}")
    window = uuid.uuid4().hex
    client = _redis()
    if client:
        total, name, forgiven = client.eval(_HIT, 1, key, int(seconds * 1000), window)
        return Attempt(key, name.decode(), total, total - forgiven)
    with _local:  # The in-process cache serves one process, so a lock is enough.
        now = time.time()
        state = cache.get(key)
        if state is None or state["until"] <= now:
            state = {"window": window, "until": now + seconds, "total": 0, "forgiven": 0}
        state["total"] += 1
        cache.set(key, state, state["until"] - now)
    return Attempt(key, state["window"], state["total"], state["total"] - state["forgiven"])


def forgive(attempt):
    client = _redis()
    if client:
        client.eval(_FORGIVE, 1, attempt.key, attempt.window, attempt.total)
        return
    with _local:
        now = time.time()
        state = cache.get(attempt.key)
        if state and state["window"] == attempt.window and state["until"] > now:
            state["forgiven"] = max(state["forgiven"], attempt.total)
            cache.set(attempt.key, state, state["until"] - now)
