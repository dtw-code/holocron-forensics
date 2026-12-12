# HOLOCRON Forensics

Cross-contest mistake forensics for Codeforces. Give it a handle; it returns an
evidence-backed mistake profile: what you get wrong, how often, on which
concepts, and under what conditions.

> You lose rating on Div 2 C because 62% of your first attempts at problems
> rated 1500–1700 fail on tests 1–3 — you misread constraints when you solve
> under 20 minutes of pressure, and you then submit 3 more patches instead of
> re-reading.

## Run it

Two commands, two terminals. Python 3.11+ and Node 18+.

```powershell
py -3.13 -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd backend; ..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

```powershell
cd frontend; npm install; npm run dev
```

Backend on <http://localhost:8000> (API explorer at `/docs`), frontend on
<http://localhost:5173>. If the dashboard comes up blank with
`Invalid hook call` or `Cannot read properties of null (reading 'useRef')` in
the console, Vite is serving two React copies from a stale dep cache: stop the
dev server, delete `frontend/node_modules/.vite`, and start it with
`npm run dev -- --force`. On macOS or Linux use `python -m venv .venv &&
source .venv/bin/activate && pip install -r requirements.txt`, or `make api` /
`make web`.

The dashboard works before the backend does: the frontend falls back to the
contract fixtures per endpoint and flags those panels as sample data.

## Before a demo: warm the cache

Codeforces allows roughly one request every two seconds, and a cold ingest of a
heavy handle costs several calls. Never let a demo be the first fetch of a
handle. Pre-warm the four demo handles:

```powershell
.\.venv\Scripts\python.exe scripts\seed.py
```

It ingests each handle and then builds the chains, the mistake profile and the
ranked report exactly as the routes do, so it is a smoke test as well as a
cache fill — a handle that ingests but yields no findings is reported as a
failure, and the exit code is non-zero if any handle is not demo-ready:

```text
  tourist           ok   5529 submissions  3288 chains  12/12 tags  6 findings    0.1s
  jiangly           ok  11249 submissions  8213 chains  12/12 tags  6 findings    8.0s
```

`--check` reports what is already cached and fetches nothing, `--force`
re-fetches, and handles can be named on the command line or in
`HOLOCRON_DEMO_HANDLES`. Keep one handle deliberately cold to prove on stage
that it is live and not a recording; a cold heavy handle takes about 8 seconds.

On macOS or Linux the Makefile wraps the same things: `make api`, `make web`,
`make seed`, `make check`, `make test`. `make help` lists them.

## The mistake taxonomy

Codeforces does not expose submission source, so a mistake is **inferred from
the verdict signature** — verdict, how many tests passed, problem tags, problem
rating, and the timing of the retries around it. That is a deliberate choice,
not a gap: it works for any handle instantly with no uploads, and because the
rules are deterministic, every finding can name the submissions it came from. A
forensics system that cannot show its evidence is just a rating predictor.

Twelve frozen tags, each with a severity weight used to rank findings:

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

Thresholds live in `backend/app/constants.py` and nowhere else.

## Architecture

```text
Codeforces public API  ->  ingest + normalise  ->  attempt chains  ->  classifier
                                                                          |
                                      six pure analytics functions  <-----+
                                                                          |
                                           FastAPI routes  ->  React dashboard
```

The atomic unit is the **AttemptChain**: every submission by one user to one
problem in one participation context, time-ordered, with its verdict sequence,
retry timing, abandonment and mistake tags attached. Every analytics function
consumes `AttemptChain[]` and nothing else — no network, no disk — which is why
they are testable against `fixtures/chains.json` with the backend not running.

No database. `data/cache/<handle>.json` holds the normalised submissions plus
rating history; ingest once, analyse many times.

## Layout and ownership

Paths do not overlap. **Never create or edit a file outside your own paths.**

| Path | Owner |
| --- | --- |
| `backend/app/main.py`, `schemas.py`, `constants.py` | P1 |
| `backend/app/cf_client.py`, `normalize.py`, `chains.py`, `mistakes.py`, `store.py` | P1 |
| `backend/app/code_review.py`, `routes_core.py`, `routes_stub.py`, `fixtures_io.py` | P1 |
| `backend/app/analytics/**`, `routes_analytics.py` | P2 |
| `backend/tests/test_analytics.py` | P2 |
| `backend/tests/test_contract.py` | P1 |
| `frontend/**` | P3 (scaffolded in C0, P3's from Gate 1) |
| `fixtures/**` | P1 in C0, then **read-only for everyone** |
| `README.md`, `requirements.txt`, `Makefile`, `.gitignore`, `.env.example`, `scripts/**` | P1 |

Only P1 changes the contract, only on `main`. To request a change, post:
`CONTRACT CHANGE: <endpoint or type>. Need <field> as <type> because <one
line>. Blocking: yes/no.` Additive optional fields never need a gate.

## API

Base `http://localhost:8000`. Every response carries `handle` and `generatedAt`.
Every endpoint except `/api/health` and `/api/ingest` answers `404
{"detail": "not ingested"}` for a handle with no cache, so the UI has one empty
state. Handle `__notingested__` always returns that 404, for testing it.

| Method + path | Returns | Built by |
| --- | --- | --- |
| `GET /api/health` | `{"ok": true}` | P1 |
| `POST /api/ingest` | `{handle, submissionCount, contestCount, ratingPoints, cachedAt}` | P1 |
| `GET /api/profile/{handle}` | identity, rating history, totals, accuracy | P1 |
| `GET /api/mistakes/{handle}` | count and share per tag, with example chains | P1 |
| `GET /api/chains/{handle}` | raw `AttemptChain[]` | P1 |
| `POST /api/code-review` | static source-pattern findings | P1 |
| `GET /api/recurring/{handle}` | tag × topic clusters with frequency and cost | P2 |
| `GET /api/contests/{handle}` | per-contest behaviour rows | P2 |
| `GET /api/difficulty/{handle}` | rating bands, success rate, the cliff | P2 |
| `GET /api/timepressure/{handle}` | minute-buckets and the rush penalty | P2 |
| `GET /api/longitudinal/{handle}` | monthly windows, consistency, trends | P2 |
| `GET /api/report/{handle}` | ranked findings with evidence and objectives | P2 |

All twelve endpoints are now served by real code: `routes_core.py` reads the
disk cache, and `routes_analytics.py` runs P2's six pure functions over the
chains built from it. `routes_stub.py` is registered last and only answers a
path no real router claims, serving that path's fixture through the real
response model. `GET /` reports which layers are live; `HOLOCRON_STUBS=0`
turns the fallbacks off entirely, which is how the integration tests run.

## Fixtures

`fixtures/` holds one realistic response per endpoint plus `chains.json`
(73 chains) and `submissions.json` (128 submissions). They are generated by
`scripts/gen_fixtures.py` from one synthetic year of history, so every aggregate
agrees with `chains.json` — a judge can check `mistakes.json` against the chains
by hand. Regenerating is a P1 action on `main` only.

The handle in them is `arjun_k`, rated 1512; the stub routes restamp whatever
handle you ask for.

## Tests

```powershell
cd backend; ..\.venv\Scripts\python.exe -m pytest -q
```

`test_contract.py` asserts the taxonomy is internally consistent, every fixture
validates against its frozen model, no numeric field is NaN or infinite, chains
are self-consistent (`attemptCount`, `wastedSubmissions`, `attemptsToSolve` and
`solvedAt` all agree with `verdictSequence`), every report finding carries a real
submission URL, and every stub endpoint returns the contract shape and the one
empty state.

Its last section runs the **real** routers with the stubs absent, against a
cache built from the frozen fixtures: no network, no live handle. That is the
check the stub tests cannot make — a broken route, a mis-wired analytics
function or a drifted response model is invisible while a fixture answers the
same path. It asserts all nine GET endpoints return their model, the handle
lookup is case-insensitive and returns the canonical capitalisation, the
mistake profile counts exactly the tags present on the chains, every ranked
finding cites an ingested chain by `problemKey` and a real submission URL, and
the 404 empty state still holds with no fixture behind it.

## Known limits, stated plainly

- **Time-pressure buckets are not difficulty-adjusted.** Early minutes hold
  easier problems, so part of the accuracy gradient across buckets is problem
  difficulty, not pressure. The difficulty panel is the controlled view; read
  the two together.
- **`OVERFLOW_SUSPECTED` is a suspicion**, inferred from tags and test depth. The
  optional paste-your-source checker is what turns it into a proven cause.
- **No source code** is available from the Codeforces API, so no mistake tag is
  parsed from code unless you paste it in.
- **Rate limits.** Codeforces allows roughly one request every two seconds;
  ingest serialises its calls and caches aggressively.

## Why this cannot be used to cheat

It only reads history that is already public, it never touches a running
contest, and it returns no solutions — only your own recurring mistakes and what
to drill. It makes a programmer better between contests, which is the opposite
of cheating in one.
