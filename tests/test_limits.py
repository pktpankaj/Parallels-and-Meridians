"""The sign-in counter, on the in-process cache and on real Redis."""

import threading
import time
from collections import defaultdict

import pytest
from django.core.cache import cache

from apps.core import limits


@pytest.fixture(params=["local", "redis"])
def backend(request):
    return request.getfixturevalue("redis_cache") if request.param == "redis" else None


def test_counts_and_forgives_only_what_came_before(backend):
    attempts = [limits.hit("k", 60) for _ in range(4)]
    assert [a.count for a in attempts] == [1, 2, 3, 4]
    limits.forgive(attempts[2])  # The third was right. The fourth came later and still counts.
    assert limits.hit("k", 60).count == 2
    limits.forgive(attempts[0])  # A slower, older success cannot undo that.
    assert limits.hit("k", 60).count == 3


def test_success_in_an_ended_window_keeps_the_new_attempts(backend):
    old = limits.hit("k", 0.2)
    time.sleep(0.25)
    assert limits.hit("k", 60).count == 1
    limits.forgive(old)
    assert limits.hit("k", 60).count == 2


def test_forgiving_never_creates_a_counter(backend):
    attempt = limits.hit("k", 0.2)
    time.sleep(0.25)
    limits.forgive(attempt)
    assert not cache.has_key(attempt.key) if backend is None else not backend.exists(attempt.key)


def test_windows_roll_over_under_concurrency_without_losing_attempts(backend):
    """Eight workers cross several window ends. Each window must count 1, 2, 3... exactly."""
    seen, endless, stop = defaultdict(list), [], time.monotonic() + 1.5

    def work():
        while time.monotonic() < stop:
            attempt = limits.hit("busy", 0.2)
            seen[attempt.window].append(attempt.total)
            if backend and backend.pttl(attempt.key) == -1:
                endless.append(attempt)

    threads = [threading.Thread(target=work) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(seen) >= 4
    for totals in seen.values():
        assert sorted(totals) == list(range(1, len(totals) + 1))
    assert endless == []


def test_redis_counter_always_expires(redis_cache):
    attempt = limits.hit("k", 60)
    assert 0 < redis_cache.pttl(attempt.key) <= 60_000
    limits.forgive(attempt)
    assert 0 < redis_cache.pttl(attempt.key) <= 60_000
    redis_cache.persist(attempt.key)  # Even one that lost its expiry gets it back.
    limits.hit("k", 60)
    assert 0 < redis_cache.pttl(attempt.key) <= 60_000


def test_sign_in_on_redis_shares_one_window_and_recovers(world, client, redis_cache, settings):
    settings.LOGIN_FAILURE_WINDOW = 1.5
    world.owner.is_staff = True
    world.owner.save()
    good = {"username": "owner@example.test", "password": "correct-horse-battery"}
    bad = good | {"password": "wrong"}
    for url in ["/admin/login/", "/sign-in/"] * 2 + ["/sign-in/"]:
        client.post(url, bad)
    for url in ("/admin/login/", "/sign-in/"):
        assert b"Too many attempts" in client.post(url, good).content
    keys = list(redis_cache.scan_iter(f"{redis_cache.prefix}*login-failures*"))
    assert len(keys) == 1
    assert 0 < redis_cache.pttl(keys[0]) <= 1500
    time.sleep(1.6)
    assert client.post("/sign-in/", good).status_code == 302
