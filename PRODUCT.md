# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Competitive programmers on Codeforces, at their own desk, reviewing their own
public history to decide what to practise next. They know Codeforces verdicts
(WA, TLE, RE), rating bands and problem tags, but they are not data analysts:
every chart has to say what it measures, how to read it, and what a good or bad
reading looks like. Secondary audience: HOLOCRON 2026 judges evaluating the
hackathon entry.

## Product Purpose

HOLOCRON Forensics takes a Codeforces handle, ingests that programmer's full
public submission and contest history, and returns an evidence-backed mistake
profile: what they get wrong, how often, on which concepts, and under what
conditions (difficulty, solve order, time pressure), with every claim traceable
to the submissions it came from. Success: a programmer leaves knowing their one
or two most costly recurring mistakes and a concrete practice objective for
each.

## Positioning

Codeforces reports verdicts, ratings and ranks; it never connects failures
across problems and contests. Forensics treats repeated wrong submissions as
attempt chains, classifies them into a 12-tag mistake taxonomy, and ties every
finding to real submission URLs. No login, no uploads, no API key — a handle.

## Operating Context

Single-page React app (Vite, Tailwind, Recharts) talking to a FastAPI backend
on port 8000. Handles not seen before take up to ~90 s to ingest; warm handles
answer instantly. Sample fixture data fills panels before the first analysis
and when an endpoint fails, flagged as "sample data".

## Capabilities and Constraints

Seven panels, all to be kept with identical functionality (user-confirmed):
Overview (profile stats, rating history), Mistakes (12-tag counts with
drill-down to example submissions), Recurring (tag × topic clusters with trend),
Contests (per-contest results with solve order and time per problem),
Difficulty (accuracy by rating band, cliff band, mistake mix), Time pressure
(accuracy by contest minute, rush penalty, monthly longitudinal trends), Report
(ranked findings with statistic, evidence links, practice objective; prints to
A4). Data contract is the fixtures in `fixtures/*.json`; the UI must not change
the API.

## Brand Commitments

Name: HOLOCRON Forensics ("Forensics" in the UI). The user requires a dark theme.
The redesign must not read as a recolour of the previous mint-on-navy dashboard.

## Evidence on Hand

Real data for demo handles `tourist`, `Errichto`, `SecondThread`, `neal`,
`jiangly` via the backend cache; fixture data in `fixtures/`. No testimonials or
benchmarks exist; do not invent any.

## Product Principles

1. Every chart explains itself: title says the question, axes are labelled with
   units, and a one-line reading guide says what good looks like.
2. One takeaway per panel, stated in words before the chart.
3. Evidence over assertion: findings link to the submissions behind them.
4. Calm density: enough data to trust, never a wall of numbers.
5. Diagnosis, not judgement; it helps a programmer improve and cannot help anyone cheat.

## Accessibility & Inclusion

Keyboard-reachable charts and tabs, visible focus, WCAG AA contrast on the dark
theme, reduced-motion respected, colour never the only carrier of meaning.
