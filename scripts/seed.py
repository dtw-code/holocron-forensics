"""Pre-warm the disk cache for the demo handles. P1 tooling.

    python scripts/seed.py                      # the default demo handles
    python scripts/seed.py tourist jiangly      # specific handles
    python scripts/seed.py --force tourist      # re-fetch even if cached
    python scripts/seed.py --check              # report cache state, fetch nothing

Codeforces allows roughly one request every two seconds and a cold ingest of a
heavy handle costs several calls, so the demo must never be the first time a
handle is fetched. This is the plan's rate-limit mitigation: run it before
judging, then every demo handle answers from disk.

It is also a smoke test. After each ingest it builds the chains, the mistake
profile and the ranked report exactly as the routes do, and prints what a judge
would see. A handle that ingests but produces no findings is reported as a
failure, because a blank Report panel is the one thing the demo cannot survive.

Exit code is 0 only if every handle is cached and produces findings.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app import analytics, cf_client, mistakes, store  # noqa: E402

# Four spread across the rating range, so a judge can ask for a different
# profile and still get an instant answer. Override with HOLOCRON_DEMO_HANDLES
# (comma separated) or by passing handles on the command line.
DEFAULT_HANDLES = ["tourist", "Errichto", "SecondThread", "neal"]


def demo_handles() -> list[str]:
    raw = os.environ.get("HOLOCRON_DEMO_HANDLES", "")
    names = [h.strip() for h in raw.split(",") if h.strip()]
    return names or list(DEFAULT_HANDLES)


def check(handle: str) -> bool:
    """Report whether `handle` is already cached, fetching nothing."""
    record = store.load(handle)
    if record is None:
        print(f"  {handle:<16} not cached")
        return False
    age_hours = (time.time() - record["cachedAt"]) / 3600
    print(
        f"  {handle:<16} cached  "
        f"{len(record['submissions']):>5} submissions  {age_hours:>5.1f} h old"
    )
    return True


def warm(handle: str, force: bool) -> bool:
    """Ingest `handle` and prove the panels will have something to show."""
    started = time.time()
    try:
        record = store.ingest(handle, force=force)
    except cf_client.HandleNotFound:
        print(f"  {handle:<16} FAILED   no such Codeforces handle")
        return False
    except cf_client.CodeforcesError as exc:
        print(f"  {handle:<16} FAILED   {exc}")
        return False

    chains, submissions, meta = store.load_chains_and_meta(handle)
    if not chains:
        print(f"  {handle:<16} FAILED   no attempt chains in the history")
        return False

    profile = mistakes.profile(chains)
    report = analytics.build_report(chains, submissions, meta)
    findings = report.get("findings", [])
    tags = [row for row in profile["mistakes"] if row["count"]]

    print(
        f"  {record['handle']:<16} ok  "
        f"{len(submissions):>5} submissions  "
        f"{len(chains):>4} chains  "
        f"{len(tags):>2}/12 tags  "
        f"{len(findings)} findings  "
        f"{time.time() - started:>5.1f}s"
    )
    if not findings:
        print(f"  {handle:<16} FAILED   report produced no findings")
        return False
    return True


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    force = "--force" in argv
    only_check = "--check" in argv
    handles = args or demo_handles()

    print(f"cache: {store.cache_dir()}")
    if only_check:
        print(f"checking {len(handles)} handle(s), fetching nothing")
        ok = [check(h) for h in handles]
    else:
        print(
            f"warming {len(handles)} handle(s)"
            f"{', forced re-fetch' if force else ''}"
        )
        ok = [warm(h, force) for h in handles]

    failed = len(ok) - sum(ok)
    print(f"\n{sum(ok)}/{len(ok)} ready" + (f", {failed} FAILED" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
