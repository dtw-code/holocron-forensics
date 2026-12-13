---
version: 1
slug: "frontend-src-app-tsx"
primary_target: "frontend/src/App.tsx"
related_targets: ["frontend/src/lib"]
---

# Surface brief: Forensics dashboard (frontend/src)

Scope: whole single-page dashboard, all seven panels plus shell, loading, error and empty states. Mode: Operate. Audience: Codeforces programmers self-diagnosing at their desk (PRODUCT.md). Job: understand their costliest recurring mistakes and under which conditions they happen. Constraints: same functionality and API contract; seven panels; demo handle chips, tab navigation, print report keep working; dark theme pinned by the user. Must not read as a recolour of the old mint-on-navy UI; no chart without context; not too dense.

## Direction contract

THESIS: The dashboard reads like a weather forecast bulletin for your contest habits: aligned strips on one shared axis, an outlook sentence before every chart, and a printed key for every colour. It refuses the KPI-card-plus-chart grid every analytics dashboard ships.

OWN-WORLD: Night-broadcast slate ground (#0f1519) with a raised slate shell bar; sunshine gold (#f2c14e) for the primary series, current tab and focus; a five-step radar ramp green → olive → amber → orange → red that always means "how much trouble", always shipped with its key; sky blue as the second series. Atkinson Hyperlegible Next for all text, Atkinson Hyperlegible Mono for every figure. 1px hairline strip dividers, 8px radii, no glow, no gradients except the ramp key.

STORY: The programmer enters a handle (or a demo handle), sees each panel open with a plain question and an outlook sentence carrying the headline figure, then reads the strips underneath against labelled axes and the key, then drills into mistakes and follows evidence links to Codeforces submissions, then prints the report.

FIRST VIEWPORT: Slate top bar: brand, handle field with Analyse button, demo handles; tab row below with gold underline on the current tab. Main: panel question as h1 with how-to-read line, outlook band with large mono headline figure plus sentence, then the panel's meteogram strips with left-column strip labels and a shared bottom axis, with a right column holding the colour key and secondary facts on wide screens.

FORM: Weather chart (meteogram + rain-radar bulletin), position 6 of the grounded list in re-roll round 1, chosen by the user in re-roll round 2. seed:d7acb938fb82e3e5

FINISH: "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

Raises kept: fixed-size labels on every data point (transit); legend as a first-class table (orienteering); one sans + one mono on hairlines (annual); figures right-aligned with units in headers (j-card); problem codes link to submissions (event catalog).
