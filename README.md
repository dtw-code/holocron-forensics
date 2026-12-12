# HOLOCRON Forensics

**Codeforces tells you *that* you failed test 3. It never tells you that you
fail test 3 on greedy problems, only in contests, only after minute 60.**

Give it a Codeforces handle. It reads that programmer's entire public history
and returns an evidence-backed mistake profile: what they get wrong, how often,
on which concepts, and under what conditions — with every claim traceable to
the submissions it came from.

```text
You lose rating on Div 2 C because 62% of your first attempts at problems rated
1500–1700 fail on tests 1–3 — you misread constraints when you solve under 20
minutes of pressure, and you then submit 3 more patches instead of re-reading.
```

That is the shape of the output. No login, no uploads, no API key — just a
handle.

---

## The problem we chose

**HOLOCRON 2026, Problem Statement 2 — Cross-Contest Performance and Mistake
Forensics System.**

> Develop an intelligent analytical platform that investigates a competitive
> programmer's historical submissions and completed contest records to identify
> the underlying reasons behind inconsistent performance and recurring
> problem-solving failures.
>
> Traditional competitive programming platforms report verdicts, ratings and
> rankings but provide limited insight into the reasoning and implementation
> patterns responsible for a programmer's performance.
>
> The proposed system must combine submission-level analysis with contest-level
> behavioural analytics to uncover recurring mistakes, identify their
> relationships with specific concepts, and understand how factors such as
> problem difficulty, solve order and time pressure influence performance.
>
> Rather than treating every wrong submission as an isolated failure, the system
> must construct a historical mistake profile that explains repeated errors,
> measures their impact and generates targeted improvement objectives.
>
> The central challenge is to transform fragmented submission and contest
> records into an evidence-backed diagnostic system that helps programmers
> understand and eliminate their recurring weaknesses.

The hackathon theme is *building technology that strengthens the competitive
programming ecosystem **without enabling cheating***. We take that seriously
enough that it shaped the architecture — see
[Why this cannot be used to cheat](#why-this-cannot-be-used-to-cheat).

### Every expected capability, and where it lives

| Capability required by the PS | Where you see it | Backed by |
| --- | --- | --- |
| Historical data integration | Type a handle → full history ingested | `POST /api/ingest` |
| Automated mistake classification | Mistakes panel, 12-tag taxonomy | `mistakes.py` |
| Recurring error detection | Recurring panel: tag × topic clusters | `/api/recurring` |
| Contest behaviour analysis | Contests panel: solve order, retries, abandonment | `/api/contests` |
| Difficulty-performance correlation | Difficulty panel, with the cliff band marked | `/api/difficulty` |
| Time-pressure analysis | Time pressure panel, rush penalty | `/api/timepressure` |
| Longitudinal performance analytics | Consistency and per-tag trends over months | `/api/longitudinal` |
| Evidence-based improvement reports | Report panel: pattern, statistic, evidence, objective | `/api/report` |

All eight are visible in the UI, not just reachable through the API.

---

## Run it

Python 3.11+ and Node 18+. Two terminals.

```powershell
py -3.13 -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

```powershell
cd frontend; npm install; npm run dev
```

Open <http://localhost:5173>. The API explorer is at
<http://localhost:8000/docs>.

On macOS or Linux: `python -m venv .venv && source .venv/bin/activate && pip
install -r requirements.txt`, then `make api` and `make web`.

### What to type

**A Codeforces handle. That is the entire input.** Case-insensitive, exactly as
it appears on the profile — `tourist`, `jiangly`, `Errichto`, or your own.

Press **Analyse**. The first fetch for a handle takes a few seconds (about 8 for
a heavy account); after that it is cached on disk and reopens in about 0.1s.
A handle that does not exist returns a clear *Handle not found*.

> If a panel shows a small amber **"sample data"** chip, that panel could not
> reach the backend and is rendering a frozen fixture instead. No chip means
> live data.

### Before a demo: warm the cache

Codeforces allows roughly one request every two seconds. Never let a demo be
the first fetch of a handle.

```powershell
.\.venv\Scripts\python.exe scripts\seed.py
```

This is a smoke test as much as a cache fill: it ingests each handle, then
builds the chains, mistake profile and ranked report exactly the way the routes
do, and fails loudly if a handle ingests but produces nothing worth showing.

```text
  tourist           ok   5529 submissions  3288 chains  12/12 tags  6 findings    0.1s
  jiangly           ok  11249 submissions  8213 chains  12/12 tags  6 findings    8.0s
```

`--check` reports what is cached without fetching; `--force` re-fetches. Handles
come from the command line or `HOLOCRON_DEMO_HANDLES`.

<details>
<summary><b>Troubleshooting:</b> the dashboard loads blank</summary>

If the console shows `Invalid hook call` or `Cannot read properties of null
(reading 'useRef')`, Vite is serving two React copies from a stale dependency
cache. It is not your code:

```powershell
cd frontend; Remove-Item -Recurse -Force node_modules\.vite; npm run dev -- --force
```

</details>

---

## What you actually see

Seven panels, one page, no navigation to get lost in.

| Panel | What it answers |
| --- | --- |
| **Overview** | How much have you solved, how accurate are you first time, how has your rating moved |
| **Mistakes** | Which of the 12 mistake types do you actually commit — *click any bar to see the real submissions* |
| **Recurring** | Which mistake × topic pairs keep coming back, what they cost, and whether they are getting better or worse |
| **Contests** | Per contest: solve order vs expected order, minutes per problem, wasted submissions, what you abandoned |
| **Difficulty** | Success rate and first-attempt accuracy by rating band, and the band where you fall off a cliff |
| **Time pressure** | Accuracy by minute-bucket inside contests, and your rush penalty |
| **Report** | The diagnosis: ranked findings, each with a statistic, linked evidence and one concrete objective. Printable to A4 |

Real output, from a live run:

```text
First-attempt accuracy drops 38.5 percentage points in the last active bucket.
```

Every finding in the Report panel carries 2–3 evidence links that open the
actual Codeforces submission. Click a bar in the Mistakes panel and you get the
problem, its rating, the full verdict sequence as coloured chips, the attempt
count and a link out. **Nothing in this product is generated prose.**

---

## How it works

```text
Codeforces public API  ->  ingest + normalise  ->  attempt chains  ->  classifier
                                                                          |
                                      six pure analytics functions  <-----+
                                                                          |
                                           FastAPI routes  ->  React dashboard
```

### The constraint that shaped everything

**The Codeforces API does not return submission source code.** It gives the
verdict, how many tests passed, time and memory used, the language, and the
problem's rating and tags — nothing more.

So a mistake is **inferred from the verdict signature**: the verdict, the test
index it died on, the problem's tags and rating, and the timing of the retries
around it. A `WRONG_ANSWER` that dies on test 2 is a misread statement. The same
verdict on test 40 is a missed edge case. Those are different diseases with the
same symptom, and the test index separates them.

This is a deliberate design choice, not a gap. It works for **any** handle
instantly with no uploads, and because the rules are deterministic, every
finding can name the submissions it came from.

> A forensics system that cannot show its evidence is just a rating predictor.

### The AttemptChain

The atomic unit is one programmer's full run at one problem in one context —
time-ordered, with its verdict sequence, retry gaps, abandonment and mistake
tags attached.

Every analytics function takes `AttemptChain[]` and nothing else. No network,
no disk, no globals. That is why the whole analytics layer is testable with the
backend not even running.

### The taxonomy: 12 tags, frozen

| Tag | Fired when | Weight |
| --- | --- | --- |
| `MISREAD_STATEMENT` | `WRONG_ANSWER` passing ≤ 2 tests — it died on the samples | 2 |
| `EDGE_CASE_BOUNDARY` | `WRONG_ANSWER` passing ≥ 5 tests — the approach was right | 2 |
| `OVERFLOW_SUSPECTED` | `WRONG_ANSWER` deep in the tests on a math-tagged problem rated ≥ 1400 | 2 |
| `COMPLEXITY_TLE` | `TIME_LIMIT_EXCEEDED` | 3 |
| `MEMORY_BLOWUP` | `MEMORY_LIMIT_EXCEEDED`, or over 220 MB | 1 |
| `RUNTIME_INDEX_ERROR` | `RUNTIME_ERROR` | 1 |
| `COMPILE_HASTE` | `COMPILATION_ERROR` | 1 |
| `INTERACTIVE_FLUSH` | `IDLENESS_LIMIT_EXCEEDED` | 1 |
| `WRONG_ALGORITHM_CHOICE` | the chain mixes WA and TLE, or shows ≥ 3 distinct failing verdicts | 3 |
| `PATCH_LOOP` | ≥ 3 failed attempts with gaps under 4 minutes | 2 |
| `GIVE_UP_ABANDONED` | abandoned after at least one failure | 2 |
| `SLOW_IMPLEMENTATION` | solved, but above the 75th percentile solve time for that rating band | 1 |

The weight ranks findings. Every threshold lives in
`backend/app/constants.py` and nowhere else, so the taxonomy can be audited in
one file.

### No model, no database

**No trained model.** Deterministic rules, so the same handle always produces
the same findings and a judge can re-run and check them by hand. An LLM would
make the output unfalsifiable, which is the opposite of forensics.

**No database.** `data/cache/<handle>.json` holds the normalised submissions
and rating history. Ingest once, analyse many times.

---

## API

Base `http://localhost:8000`. Every response carries `handle` and `generatedAt`.
Every endpoint except `/api/health` and `/api/ingest` answers
`404 {"detail": "not ingested"}` for an unknown handle, so the UI has exactly
one empty state.

| Method + path | Returns |
| --- | --- |
| `GET /api/health` | `{"ok": true}` |
| `POST /api/ingest` | `{handle, submissionCount, contestCount, ratingPoints, cachedAt}` |
| `GET /api/profile/{handle}` | identity, rating history, totals, accuracy |
| `GET /api/mistakes/{handle}` | count and share per tag, with example chains |
| `GET /api/chains/{handle}` | raw `AttemptChain[]` |
| `POST /api/code-review` | static source-pattern findings |
| `GET /api/recurring/{handle}` | tag × topic clusters with frequency and cost |
| `GET /api/contests/{handle}` | per-contest behaviour rows |
| `GET /api/difficulty/{handle}` | rating bands, success rate, the cliff |
| `GET /api/timepressure/{handle}` | minute-buckets and the rush penalty |
| `GET /api/longitudinal/{handle}` | monthly windows, consistency, trends |
| `GET /api/report/{handle}` | ranked findings with evidence and objectives |

All twelve are served by real code. `routes_stub.py` is registered last and only
answers a path no real router claims, serving that path's fixture through the
real response model — which is how the dashboard was clickable from minute 20 of
the build. `GET /` reports which layers are live; `HOLOCRON_STUBS=0` turns the
fallbacks off completely, which is how the integration tests run.

### Optional: paste your source

`POST /api/code-review` runs static pattern checks over a pasted submission and
flags concrete causes — a 32-bit multiply that should be 64-bit, `pow()` on
integers, `endl` in a hot output loop. This is what turns a *suspected* overflow
into a proven one. It is strictly optional; the dashboard is complete without
it.

---

## Tests

```powershell
cd backend; ..\.venv\Scripts\python.exe -m pytest -q
```

**84 tests, and they pass with the fixture fallbacks both on and off.**

The contract tests assert that the taxonomy is internally consistent, every
fixture validates against its frozen model, no numeric field is NaN or infinite,
and every chain agrees with its own verdict sequence — `attemptCount`,
`wastedSubmissions`, `attemptsToSolve` and `solvedAt` all have to line up.

The integration tests are the interesting half. They run the **real** routers
with the stubs absent, against a cache built from the frozen fixtures: no
network, no live handle. That is the check a fixture-backed test cannot make — a
broken route or a drifted response model is invisible while a stub answers the
same path with the same shape. They assert that all nine GET endpoints return
their model, that handle lookup is case-insensitive and returns the canonical
capitalisation, that the mistake profile counts exactly the tags present on the
chains, and that every ranked finding cites a real ingested chain and a real
submission URL.

An account with no history was checked too: every endpoint returns 200 with no
`NaN`, `Infinity` or `undefined`.

### Fixtures

`fixtures/` holds one realistic response per endpoint, plus `chains.json`
(68 chains) and `submissions.json` (124 submissions), generated by
`scripts/gen_fixtures.py` from one synthetic year of history. Every aggregate is
derived from `chains.json`, so a judge can check `mistakes.json` against the
chains by hand. All twelve mistake tags and all three trend states appear, so
every visual state has something to render.

---

## Known limits, stated plainly

We would rather tell you these than have you find them.

- **Time-pressure buckets are not difficulty-adjusted.** Early contest minutes
  hold easier problems, so part of the accuracy gradient across buckets is
  problem difficulty, not pressure. The Difficulty panel is the controlled view;
  read the two together.
- **`OVERFLOW_SUSPECTED` is a suspicion.** It is inferred from tags and test
  depth. The paste-your-source checker is what turns it into a proven cause.
- **No mistake is parsed from source code** unless you paste it in, because the
  API does not expose it.
- **Rate limits are real.** Codeforces allows roughly one request every two
  seconds. Ingest serialises its calls and caches aggressively; warm the cache
  before a demo.
- **A handle with almost no history gets thin panels.** The data is honest about
  being thin rather than inventing a pattern — a finding with no supporting
  evidence is omitted, never padded.

---

## Why this cannot be used to cheat

The hackathon theme asks for technology that strengthens competitive programming
*without enabling cheating*. This design cannot be turned to it:

- It reads **only history that is already public** on Codeforces.
- It **never touches a running contest** — no scraping, no login, no automation
  against live rounds.
- It **returns no solutions, no hints and no code** for any problem. The output
  is your own recurring mistakes and what to drill.

It makes a programmer better *between* contests, which is the opposite of
cheating *in* one.

---

## How it was built

Three agents, three hours, one repository, four synchronisation gates.

The first commit froze the entire contract — Pydantic models for all twelve
endpoints, the 12-tag taxonomy, and one realistic fixture per endpoint served by
stub routes. That cost 18 minutes and bought the other two lanes 160 minutes of
completely unblocked work: the analytics engine could assert against real
shapes, and the dashboard was clickable long before a single real endpoint
existed.

File ownership was disjoint by construction, so the three lanes never edited the
same file and integration produced **zero merge conflicts**.

```text
backend/app/        ingest, chains, classifier, core routes
backend/app/analytics/   six pure functions, one per analysis
frontend/src/       seven panels, no router, no state manager
fixtures/           the frozen contract, read-only after commit 1
scripts/seed.py     cache warmer and pre-demo smoke test
```

Stack: FastAPI + Pydantic, React + Vite + Recharts, and plain dicts instead of
pandas — the data is a few thousand submissions, and a dependency that buys
nothing costs debugging time.
