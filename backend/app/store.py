"""Disk cache, one JSON file per handle, and the ingest that fills it.

Owned by P1. `data/cache/<handle>.json` holds the user card, rating history and
normalised submissions: ingest once, analyse many times.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, Optional

from . import cf_client, chains, normalize

REPO_ROOT = Path(__file__).resolve().parents[2]
PROBLEMSET_MAX_AGE_SECONDS = 24 * 3600

# Codeforces handles: letters, digits, "_", "-", ".". Anything else never
# reaches the filesystem or the API.
_HANDLE_RE = re.compile(r"[A-Za-z0-9_.\-]{2,32}")


def cache_dir() -> Path:
    """Relative HOLOCRON_CACHE_DIR resolves against the repo root, not the cwd."""
    return REPO_ROOT / (os.environ.get("HOLOCRON_CACHE_DIR") or "data/cache")


def _path(handle: str) -> Optional[Path]:
    if not _HANDLE_RE.fullmatch(handle) or not handle.strip("."):
        return None
    return cache_dir() / f"{handle.lower()}.json"  # handles ignore case


def _read(path: Path) -> Optional[Any]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return None


def _write(path: Path, data: Any) -> None:
    """Write via a temp file so a reader never sees half a cache."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def load(handle: str) -> Optional[Dict[str, Any]]:
    """The cached record, or None if the handle has not been ingested."""
    path = _path(handle)
    return _read(path) if path else None


def _problemset() -> Dict[str, Dict[str, Any]]:
    """Shared problem ratings and tags, refreshed daily.

    Only used to backfill, so a failure falls back to the stale copy or nothing
    rather than failing the ingest.
    """
    path = cache_dir() / "_shared" / "problemset.json"
    cached = _read(path)
    if cached and time.time() - path.stat().st_mtime < PROBLEMSET_MAX_AGE_SECONDS:
        return cached
    try:
        index = normalize.problem_index(cf_client.problemset_problems())
    except cf_client.CodeforcesError:
        return cached or {}
    _write(path, index)
    return index


def ingest(handle: str, force: bool = False) -> Dict[str, Any]:
    """Return the record for `handle`, fetching it unless already cached.

    Raises cf_client.HandleNotFound or cf_client.CodeforcesError.
    """
    handle = handle.strip()
    path = _path(handle)
    if path is None:
        raise cf_client.HandleNotFound(f"not a Codeforces handle: {handle!r}")
    if not force:
        cached = _read(path)
        if cached:
            return cached

    user = cf_client.user_info(handle)
    name = user.get("handle", handle)  # canonical capitalisation
    rating = cf_client.user_rating(name)
    status = cf_client.user_status(name)
    record = {
        "handle": name,
        "cachedAt": int(time.time()),
        "user": user,
        "ratingHistory": [normalize.normalize_rating(r) for r in rating],
        "submissions": normalize.normalize_submissions(status, name, _problemset()),
    }
    _write(path, record)
    return record


def summary(record: Dict[str, Any]) -> Dict[str, Any]:
    """The `POST /api/ingest` response body."""
    points = len(record["ratingHistory"])
    return {
        "handle": record["handle"],
        "submissionCount": len(record["submissions"]),
        "contestCount": points,  # rated contests, as in the fixtures
        "ratingPoints": points,
        "cachedAt": record["cachedAt"],
    }


def load_chains_and_meta(handle: str):
    """(chains, submissions, meta) for the analytics routes.

    Raises KeyError if the handle has not been ingested.
    """
    record = load(handle)
    if record is None:
        raise KeyError(handle)
    submissions = record["submissions"]
    meta = {
        "handle": record["handle"],
        "generatedAt": int(time.time()),
        "userRating": record["user"].get("rating"),
        "ratingHistory": record["ratingHistory"],
    }
    return chains.build_chains(submissions), submissions, meta
