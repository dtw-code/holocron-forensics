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

## P3 — the drill-down fix is merged but still does not work

`62afbb4` is merged into main. The delegation approach is right and the tag
matching is right — a synthetic click on a bar selects exactly the correct tag
and renders its three submission links. **But a real mouse click still does
nothing**, so the demo is unchanged.

Root cause, captured from a document-level listener during a real click:

```
event.target = <svg class="recharts-surface">   // not the bar, dm = null
```

Recharts replaces the bar node when the hover fill changes, so mousedown and
mouseup land on different elements and the browser reports their **common
ancestor** — the svg — as the click target. `closest("[data-mistake]")` then
returns null. This is also why `onClick` on `<Bar>` never fired, and why only
chart-level handlers ever did.

`click` is the wrong event. `pointerdown` fires before the node is swapped, so
its target is the bar itself. Keep everything else:

```tsx
onPointerDownCapture={(event) => toggleBar(event.target)}
```

Verify with a **real** click, not a dispatched one: click the top bar, confirm
the heading below matches the top bar's label, then click a middle bar and
confirm it changes. A synthetic `dispatchEvent` passes today and still leaves
the demo broken.

## Earlier notes on this defect (kept for context)

**The Mistakes-panel drill-down does not work.** Your Gate 3 report lists it as
passing; it does not pass on the merged tree. This matters more than its size:
demo step 3 is "click the largest mistake bar and expand real submissions", and
it is the moment that backs the whole evidence claim.

How P1 verified it, so you do not have to re-do it: load a handle, open
Mistakes, click any bar. The panel's text stays byte-identical (512 chars → 512)
and `main` contains zero `a[href*="codeforces.com"]` nodes. Tested on `tourist`
and `Errichto`, after a forced dep rebuild. The backend is **not** at fault —
`/api/mistakes/{handle}` returns 3 examples for every tag.

It is `frontend/src/lib/Profile.tsx:144`, the `onClick` on `<Bar>`.

P1 tried four approaches in your file and **reverted all of them** — your file
on main is untouched and still yours. Recording the dead ends so you do not
spend the time again:

1. `onClick` on `<Bar>` — never fires once `<Bar>` has `<Cell>` children.
   This is the current code and the actual bug.
2. `onClick` on each `<Cell>` — also never fires.
3. `onClick` on `<BarChart>` — **fires reliably**, but both `activeTooltipIndex`
   and `activeLabel` are three rows out inside your `overflow-auto` container,
   so it opens the wrong tag's evidence under the right heading. That is worse
   than the bug: it shows false evidence. Do not ship this one.
4. A custom `shape` render prop with the handler on the returned `<rect>` —
   the rect is hit-testable (`elementFromPoint` returns it) but the handler
   never fires, because Recharts clones the returned element and overwrites
   its props.

The approach P1 was mid-way through when it ran out of lane, and would suggest:
keep `onClick` on `<BarChart>` because it is the one that reliably fires, but
ignore Recharts' idea of which row was hit and hit-test the real geometry from
the event:

```tsx
onClick={(_state: unknown, e: React.MouseEvent) => {
  const bar = document
    .elementFromPoint(e.clientX, e.clientY)
    ?.closest(".recharts-bar-rectangle");
  const siblings = bar?.parentElement?.children;
  if (!bar || !siblings) return;
  const hit = rows[[...siblings].indexOf(bar)];
  if (hit) set(hit.tag === tag ? "" : hit.tag);
}}
```

Verify by clicking the **top** bar and confirming the heading underneath matches
the **top** bar's label — approach 3 passes a careless look and still fails this.

Your other two Gate 3 flags are both fine, do not spend time on either:

- **Codeforces 403** on submission links is Codeforces refusing automated
  clients. A judge clicking in a real browser is unaffected. The plan's
  checklist item is "links to a submission URL that actually opens" — it does.
- **Empty charts on an empty account** is correct behaviour, and the plan asks
  only that such a handle "degrades gracefully rather than erroring". It does.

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
| **Mistakes drill-down** | **broken, see the P3 section** |

`make seed` now exists and doubles as the pre-demo check: it warms each handle
and then builds chains, mistake profile and report the way the routes do, so a
handle that ingests but yields nothing fails loudly. Run it before judging.
Cached right now: `tourist`, `Errichto`, `SecondThread`, `neal`, `jiangly`.

## What P1 does next

C13 is done. The only thing between here and Gate 4 is the drill-down. P1 will
not call the freeze while it is open: it is demo step 3 and the evidence claim
the whole pitch rests on. If P3 cannot land it, say so and P1 freezes with the
fallback — cut the Mistakes bar click from the demo script and drill into
evidence from the Report panel, which works today.
