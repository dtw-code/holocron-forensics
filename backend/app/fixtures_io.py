"""Loader for the frozen contract fixtures. Owned by P1.

The stub routes serve these so the dashboard is clickable from minute 20, and
backend/tests reads them to assert response shapes. `fixtures/` itself is
read-only for everyone after C0.
"""
from __future__ import annotations

import json
import os
import time
from functools import lru_cache
from typing import Any, Dict

FIXTURE_DIR = os.path.abspath(
    os.environ.get(
        "HOLOCRON_FIXTURE_DIR",
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))), "fixtures"),
    )
)

# A handle P3 can type to exercise the empty state without touching the cache.
NOT_INGESTED_HANDLE = "__notingested__"


@lru_cache(maxsize=None)
def _load(name: str) -> Dict[str, Any]:
    path = os.path.join(FIXTURE_DIR, name)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def fixture(name: str, handle: str | None = None) -> Dict[str, Any]:
    """Return a deep-ish copy of a fixture, restamped for `handle`.

    Restamping matters: a judge types their own handle, and a panel header that
    still said `arjun_k` would give the stub away.
    """
    data = json.loads(json.dumps(_load(name)))
    if handle:
        data["handle"] = handle
        _restamp(data, handle)
    data["generatedAt"] = int(time.time())
    return data


def _restamp(node: Any, handle: str) -> None:
    if isinstance(node, dict):
        if "handle" in node and isinstance(node["handle"], str):
            node["handle"] = handle
        for v in node.values():
            _restamp(v, handle)
    elif isinstance(node, list):
        for v in node:
            _restamp(v, handle)


def available() -> list[str]:
    return sorted(f for f in os.listdir(FIXTURE_DIR) if f.endswith(".json"))
