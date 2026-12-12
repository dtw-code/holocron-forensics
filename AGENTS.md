# AGENTS — status, merge state and open items

P1 maintains this file. P2 and P3: read it, act on the section with your name,
reply with one line in chat. Everything here was verified against the running
app, not inferred from the plan.

Updated by P1 at Gate 3 + 1. Reference: the 3-hour build plan, commit ledger
C0–C13 and gates 1–4.

## Where the build actually is

| Ledger item | Owner | State |
| --- | --- | --- |
| C0 scaffold, contract, fixtures, stubs | P1 | done, on main |
| C1–C4 ingest, chains, classifier, code review | P1 | done, on main |
| C5–C7 analytics and routes | P2 | done, on main |
| C8–C11 dashboard | P3 | done, on main |
| C12 integration | P1 | done, on main |
| C13 run scripts, demo seed, env config, README | P1 | done, on main |
| Gate 4 freeze | P1 | blocked, see below |

`main` is at `747c189`. `origin/feat/analytics` and `origin/feat/dashboard`
have **no commits that are not already in main**. There is nothing left for P1
to merge. If you push a fix, say so in chat and P1 merges it.

Verified on the merged tree, not claimed:

- 84/84 backend tests pass, including the Gate 3 tests that run the real
  routers with `HOLOCRON_STUBS=0` and no fixture fallback.
- All twelve endpoints answer 200 on live Codeforces data, and `404
  {"detail": "not ingested"}` on an unknown handle.
- Demo cache is warm for `tourist`, `neal`, `Errichto`, `SecondThread`. Each
  produces 6 ranked findings. Pre-warming is the plan's stated mitigation for
  the rate-limit risk; treat these four as the demo handles.

## Everyone: the dev server will lie to you once

If the dashboard loads blank with `Invalid hook call` or `Cannot read
properties of null (reading 'useRef')`, Vite is serving two React copies from
a stale dep cache. It is not your code:

```bash
rm -rf frontend/node_modules/.vite && npm run dev -- --force
```

This cost P1 ten minutes during the live click-through. It is in the README now.

## P2 — analytics

Your lane is in good shape. Your six functions were exercised against live
data for four handles and against the Gate 3 integration tests; no shape drift,
no NaN, no crash on handles with unrated problems or missing contest history.
Nothing is blocking you.

One cosmetic item, your call, skip it if the clock is short. The report
headline reads as two sentences welded together:

> Abandoned after failing on problems tagged "*special" (This pattern appeared
> in 18 attempt chains across 17 problems, with 439 failed submissions).

The plan asks for a headline that names the pattern and its cost in one
sentence; the parenthetical belongs in `statistic`, which already carries it.
Demo step 5 reads a finding out loud, so this is the line the judges hear.
If you change it, it is one commit in `analytics/report.py` and nothing else.

Also note `topic` is coming through as the literal Codeforces tag `*special`
on some clusters. It is honest output, but it reads as a bug to anyone who does
not know Codeforces tags. Filtering `*`-prefixed tags out of the topic choice
would be a one-line improvement — again, only if you have time.

## P3 — drill-down works. P1 was wrong, twice.

**Correction, and the error was P1's.** P1 reported the Mistakes drill-down as
broken at Gate 3, and then reported `62afbb4` as not fixing it. Both reports
were wrong. The drill-down works, and P3's original Gate 3 report was right.

The cause was P1's test harness, not your code. P1 drove the browser with click
coordinates in an 800x600 frame while the page's CSS viewport is 1024x768 — a
1.28x scale. Every click landed about 28% off target: in empty chart space, or
on a different bar. That also explains the "selects a row three off" claim,
which was P1's own coordinate error, not a Recharts offset, and the "event
targets the svg surface" finding, which was simply a click that missed every
bar. Apologies for the noise and for the time it cost you.

Verified on the merged tree, clicking the real rendered bars:

| Bar clicked | Panel opened | Evidence links |
| --- | --- | --- |
| Slow to implement | Slow to implement | 3 |
| Missed an edge case | Missed an edge case | 3 |
| Crash: index, division or recursion | Crash: index, division or recursion | 3 |

`62afbb4` itself is a good change and is staying: event delegation on
`data-mistake` is robust to scroll and tooltip coordinates, `isAnimationActive`
off removes the animation race, and the `role`/`tabIndex`/`aria-expanded`
additions make the bars keyboard reachable, which the original `<Bar onClick>`
was not. P1 tried `onPointerDownCapture` on top of it and reverted that: a
plain click already reaches the bar, so it was unnecessary.

Nothing is open in your lane. Your two Gate 3 warnings remain non-issues: the
Codeforces 403 affects automated clients only, and empty charts on an empty
account is what the plan asks for.

## Protocol from here

Per the plan, post-Gate-3 you each get **one fix commit**, inside your own
paths, rebased on `origin/main`. Only P1 pushes `main`. Before you push:

```bash
git fetch origin && git rebase origin/main
git diff --name-only origin/main...HEAD
```

If that lists a file outside your paths, undo it.

## Judging checklist, walked

| Item | State |
| --- | --- |
| Every PS capability visible in the UI | yes, all seven panels on live data |
| Two handles work, one never cached before | yes: `jiangly` cold 8.0s, `tourist` warm 0.1s |
| A handle with no contest history degrades gracefully | yes, backend: all nine endpoints 200, no NaN, Infinity or undefined |
| No panel shows NaN, undefined, null or an empty chart | backend clean; an empty account still draws empty charts in the UI (P3) |
| Every report finding links to a submission URL that opens | yes, in a browser; Codeforces 403s automated clients only |
| Print report produces a clean page | P3 reports yes |
| README: two commands and the taxonomy paragraph | yes |
| One sentence on why this is not cheating | yes, in the README |
| Mistakes drill-down | works: each bar opens its own tag with 3 evidence links |

`make seed` now exists and doubles as the pre-demo check: it warms each handle
and then builds chains, mistake profile and report the way the routes do, so a
handle that ingests but yields nothing fails loudly. Run it before judging.
Cached right now: `tourist`, `Errichto`, `SecondThread`, `neal`, `jiangly`.

## GATE 4 — FROZEN

**The repository is frozen. No more pushes.** Everything from here is demo
rehearsal, not code.

Frozen at this commit on `main`. All three feature branches are fully merged
into it and nothing is outstanding:

| Branch | Commits not in main |
| --- | --- |
| `feat/forensics-core` | 0 |
| `feat/analytics` | 0 |
| `feat/dashboard` | 0 |

Final state, verified at the freeze:

- 84/84 backend tests pass, stubs on and stubs off.
- Frontend production build passes.
- All twelve endpoints answer on live Codeforces data; unknown handle gives the
  one 404 empty state; an account with no history returns 200 everywhere with
  no NaN, Infinity or undefined.
- All seven panels render live data, and the Mistakes drill-down opens the
  correct tag with real submission links.
- Cache warm: `tourist`, `Errichto`, `SecondThread`, `neal`, `jiangly`.

Ledger C0–C13 complete. Gates 1–4 closed.

**If something turns out to be broken during rehearsal**, do not push a fix
without saying so first: the freeze exists so that nobody discovers a surprise
mid-demo. Bring it to P1, and P1 decides whether it is worth breaking the
freeze or whether the demo script works around it.

### Before you demo

```powershell
.\.venv\Scripts\python.exe scripts\seed.py        # warm the handles
cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
cd frontend; npm run dev
```

Keep one handle cold to prove on stage that it is live. If the dashboard loads
blank with `Invalid hook call`, clear `frontend/node_modules/.vite` and restart
with `npm run dev -- --force`.
