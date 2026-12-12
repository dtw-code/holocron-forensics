"""Codeforces public API client. Owned by P1.

No key, no login. Codeforces allows roughly one request every two seconds, so
all calls share one lock and are spaced out; throttling, 5xx and network errors
are retried with backoff.
"""
from __future__ import annotations

import os
import threading
import time
from typing import Any, Dict, List, Optional

import httpx

BASE_URL = "https://codeforces.com/api/"
MIN_INTERVAL_SECONDS = 2.0
MAX_ATTEMPTS = 4

_lock = threading.Lock()
_last_call = 0.0

# IPv4 only: on networks with broken IPv6, every connection otherwise stalls
# ~21 s before falling back. One shared client also reuses the connection.
_client = httpx.Client(transport=httpx.HTTPTransport(local_address="0.0.0.0"))


class CodeforcesError(Exception):
    """Codeforces could not be reached, or refused the request."""


class HandleNotFound(CodeforcesError):
    """The handle does not exist on Codeforces."""


def _timeout() -> float:
    return float(os.environ.get("HOLOCRON_CF_TIMEOUT") or 25)


def _send(method: str, params: Dict[str, Any]) -> httpx.Response:
    """One rate-limited GET. The lock is held so parallel requests queue."""
    global _last_call
    with _lock:
        wait = _last_call + MIN_INTERVAL_SECONDS - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        try:
            return _client.get(BASE_URL + method, params=params, timeout=_timeout())
        finally:
            _last_call = time.monotonic()


def _call(method: str, **params: Any) -> Any:
    error = "no response"
    for attempt in range(MAX_ATTEMPTS):
        if attempt:
            time.sleep(2 ** attempt)
        try:
            response = _send(method, params)
        except httpx.TransportError as exc:
            error = f"network error: {exc!r}"
            continue

        # Failures arrive as HTTP 400 with a JSON body; outages as HTML.
        try:
            body = response.json()
        except ValueError:
            body = None
        if not isinstance(body, dict):
            error = f"HTTP {response.status_code}, not JSON"
            continue
        if body.get("status") == "OK":
            return body["result"]

        error = body.get("comment") or f"HTTP {response.status_code}"
        if "limit exceeded" in error.lower() or response.status_code >= 500:
            continue
        if "not found" in error.lower() and ("handle" in params or "handles" in params):
            raise HandleNotFound(error)
        break
    raise CodeforcesError(f"{method} failed: {error}")


def user_info(handle: str) -> Dict[str, Any]:
    return _call("user.info", handles=handle)[0]


def user_status(handle: str) -> List[Dict[str, Any]]:
    """Every submission by the handle, newest first."""
    return _call("user.status", handle=handle)


def user_rating(handle: str) -> List[Dict[str, Any]]:
    """Rating changes, oldest first. Empty for an unrated user."""
    return _call("user.rating", handle=handle)


def problemset_problems(tags: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {"tags": tags} if tags else {}
    return _call("problemset.problems", **params)["problems"]
