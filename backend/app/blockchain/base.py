"""Base blockchain client: validation, retry, timeout, caching."""
from __future__ import annotations

import logging
import re
import time
from functools import wraps
from typing import Any, Callable

import requests

from app.config import settings

log = logging.getLogger("g-filid.blockchain")

# Simple in-memory TTL cache (key -> (value, expiry)).
_cache: dict[str, tuple[Any, float]] = {}


def cached_ttl(ttl: int | None = None) -> Callable:
    """Decorator: cache a method's result for ttl seconds."""
    ttl = ttl if ttl is not None else settings.rpc_cache_ttl

    def deco(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(self, *args, **kw):
            key = f"{fn.__name__}:{args}:{sorted(kw.items())}"
            now = time.time()
            hit = _cache.get(key)
            if hit and now < hit[1]:
                log.debug("cache hit %s", key)
                return hit[0]
            value = fn(self, *args, **kw)
            _cache[key] = (value, now + ttl)
            return value
        return wrapper
    return deco


def with_retry(fn: Callable) -> Callable:
    """Retry a network call up to settings.http_retries times."""
    @wraps(fn)
    def wrapper(*args, **kw):
        last_exc: Exception | None = None
        for attempt in range(1, settings.http_retries + 1):
            try:
                return fn(*args, **kw)
            except (requests.ConnectionError, requests.Timeout) as e:
                last_exc = e
                wait = 0.5 * attempt
                log.warning("attempt %d/%d failed: %s (retry in %.1fs)",
                            attempt, settings.http_retries, e, wait)
                time.sleep(wait)
        raise last_exc  # type: ignore[misc]
    return wrapper


# ---------- address validation ----------
BTC_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{25,62}$")
ETH_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")
SOL_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
TRON_RE = re.compile(r"^T[A-Za-z0-9]{33}$")


def validate(chain: str, address: str) -> bool:
    chain = chain.lower()
    if chain == "btc":
        return bool(BTC_RE.match(address))
    if chain in ("eth", "polygon", "arbitrum", "base", "evm"):
        return bool(ETH_RE.match(address))
    if chain == "sol":
        return bool(SOL_RE.match(address))
    if chain == "tron":
        return bool(TRON_RE.match(address))
    return False


class BaseClient:
    """Shared HTTP helpers for all chain clients."""

    def _get(self, url: str, **kw) -> dict:
        @with_retry
        def _do():
            r = requests.get(url, timeout=settings.http_timeout, **kw)
            r.raise_for_status()
            return r.json()
        return _do()

    def _post(self, url: str, **kw) -> dict:
        @with_retry
        def _do():
            r = requests.post(url, timeout=settings.http_timeout, **kw)
            r.raise_for_status()
            return r.json()
        return _do()
