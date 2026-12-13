---
name: HOLOCRON Forensics
description: A forecast bulletin for your contest habits; Codeforces mistake forensics on a night-broadcast slate.
colors:
  slate-ground: "#0f1519"
  slate-surface: "#151d23"
  slate-raised: "#1b252d"
  slate-shell: "#17232c"
  row-tint: "#18222a"
  hairline: "#26343e"
  hairline-strong: "#3a4b58"
  text: "#e9eef2"
  text-dim: "#a3b2bd"
  text-faint: "#7d8e9a"
  sunshine: "#f2c14e"
  sunshine-hover: "#f7d27a"
  sunshine-pressed: "#d9a93b"
  sunshine-deep: "#3a2f12"
  sunshine-ink: "#fbe3a8"
  gold-ink: "#1d1405"
  sky: "#7cb8e6"
  radar-calm: "#2f7a52"
  radar-olive: "#7d9438"
  radar-watch: "#c2912c"
  radar-orange: "#d0652e"
  radar-severe: "#c23a40"
  calm-text: "#7fd3a2"
  watch-text: "#e6c27a"
  severe-text: "#ff9a94"
typography:
  display:
    fontFamily: "Atkinson Hyperlegible Next, Segoe UI, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  headline:
    fontFamily: "Atkinson Hyperlegible Next, Segoe UI, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 700
    lineHeight: 1.3
  title:
    fontFamily: "Atkinson Hyperlegible Next, Segoe UI, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "Atkinson Hyperlegible Next, Segoe UI, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.55
  guide:
    fontFamily: "Atkinson Hyperlegible Next, Segoe UI, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Atkinson Hyperlegible Next, Segoe UI, system-ui, sans-serif"
    fontSize: "12.5px"
    fontWeight: 700
    lineHeight: 1.3
  figure-headline:
    fontFamily: "Atkinson Hyperlegible Mono, Consolas, ui-monospace, monospace"
    fontSize: "2.25rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  figure:
    fontFamily: "Atkinson Hyperlegible Mono, Consolas, ui-monospace, monospace"
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.15
    fontFeature: "tnum"
  data:
    fontFamily: "Atkinson Hyperlegible Mono, Consolas, ui-monospace, monospace"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.2
    fontFeature: "tnum"
rounded:
  mark: "2px"
  chip: "4px"
  control: "6px"
  panel: "8px"
  pill: "999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  page-top: "28px"
  page-end: "72px"
components:
  button-primary:
    backgroundColor: "{colors.sunshine}"
    textColor: "{colors.gold-ink}"
    rounded: "{rounded.control}"
    padding: "8px 16px"
  button-primary-hover:
    backgroundColor: "{colors.sunshine-hover}"
  button-primary-active:
    backgroundColor: "{colors.sunshine-pressed}"
  button-quiet:
    textColor: "{colors.text}"
    rounded: "{rounded.control}"
    padding: "8px 16px"
  input-handle:
    backgroundColor: "{colors.slate-ground}"
    textColor: "{colors.text}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
  tab:
    textColor: "{colors.text-dim}"
    padding: "10px 14px 11px"
  tab-active:
    textColor: "{colors.text}"
  chip-demo:
    textColor: "{colors.text}"
    rounded: "{rounded.pill}"
    padding: "3px 10px"
  chip-demo-active:
    backgroundColor: "{colors.sunshine-deep}"
    textColor: "{colors.sunshine-ink}"
  card:
    backgroundColor: "{colors.slate-surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "18px 20px 20px"
  outlook-band:
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "14px 20px"
    typography: "{typography.figure-headline}"
  strip-cell:
    backgroundColor: "{colors.slate-raised}"
    textColor: "{colors.text}"
    rounded: "{rounded.chip}"
    typography: "{typography.data}"
    height: "40px"
  verdict-ok:
    backgroundColor: "#14271d"
    textColor: "{colors.calm-text}"
    rounded: "{rounded.chip}"
    padding: "2px 6px"
  verdict-fail:
    backgroundColor: "#2a1517"
    textColor: "{colors.severe-text}"
    rounded: "{rounded.chip}"
    padding: "2px 6px"
  sample-flag:
    backgroundColor: "{colors.sunshine-deep}"
    textColor: "{colors.sunshine-hover}"
    rounded: "{rounded.panel}"
    padding: "3px 10px"
---

# Design System: HOLOCRON Forensics

## Overview
**Creative North Star: "The Forecast Bulletin"**

Every panel reads like a late-night weather bulletin for a programmer's contest habits. The answer comes first, in words: a panel question as the heading, a one-line guide on how to read it, then an outlook band carrying one large mono figure and the sentence that explains it. Only then come the charts, and they are meteogram strips: aligned rows that share one horizontal axis, each labelled in a fixed left column, read down a column to see one contest or one month.

The ground is a night-broadcast slate, quiet enough that colour only appears when it means something. Sunshine gold is the one accent and it carries no judgement: the primary series, the current tab, the focus ring, the headline figure. Judgement belongs to the radar ramp, five steps from green to red, and that ramp never appears without its printed key. The system refuses the KPI-card-plus-chart grid that every analytics dashboard ships, and it refuses the old mint-on-navy look it replaced.

**Key Characteristics:**
- Outlook sentence before every chart; no chart without a title question, labelled axis and reading guide.
- Meteogram strips on one shared axis, with values printed on the marks rather than hidden in tooltips.
- One sans for words, one mono for every figure, on 1px hairlines.
- Flat slate surfaces, 8px panels, no glow.
- A printed key for every colour that carries meaning.

## Colors
A cool, desaturated slate night with one warm sun and one trouble ramp; everything else is grey-blue ink.

### Primary
- **Sunshine Gold** (#f2c14e): Primary data series, current tab underline, focus outline, caret, selection, primary button, neutral outlook band tone. Hover lifts to #f7d27a, press drops to #d9a93b. Text on gold is always Gold Ink (#1d1405).
- **Sunshine Deep** (#3a2f12) with **Sunshine Ink** (#fbe3a8): the pressed/selected chip fill and its text; also the sample-data flag ground.

### Secondary
- **Sky** (#7cb8e6): The second series in any two-series strip, and links.

### Tertiary: the Radar Ramp
- **Calm** (#2f7a52), **Olive** (#7d9438), **Watch** (#c2912c), **Orange** (#d0652e), **Severe** (#c23a40): a five-step sequential ramp that only ever means "how much trouble". Each step has a paired text colour (#e9f6ee, #f4f6e4, #1d1405, #1f0c03, #fff1f1) for values printed inside cells. Calm, Watch and Severe also tone the outlook band.
- **State text** (Calm #7fd3a2, Watch #e6c27a, Severe #ff9a94): text-safe versions of the state colours for words on slate, used in verdict chips and the practice objective.

### Categorical: cause hues
Twelve fixed hues, one per mistake tag, assigned by a canonical tag order so a cause keeps its colour on every panel: lilac #b99cf0, teal #5fcfc0, rose #e78fbf, periwinkle #8fa3f0, sand #c9b98a, mauve #c07ab8, deep teal #3f9c92, indigo #6d7fd6, blush #f0b8d0, heather #9a8fc0, linen #d6c7a8, slate #7d8e9a. They deliberately avoid gold, sky and the ramp's greens, ambers and reds.

### Domain: Codeforces rank zones
The rating history chart shades Codeforces' own rank bands (Newbie #8b949c through Legendary GM #ff3b3b) as translucent zones, so the chart reads like a forecast map. These colours belong to Codeforces and are used only for rank.

### Neutral
- **Slate Ground** (#0f1519): page and input background.
- **Slate Shell** (#17232c): the sticky top bar.
- **Slate Surface** (#151d23): cards, side panels, readings strip.
- **Slate Raised** (#1b252d): empty strip cells, bar tracks, meters, tooltips.
- **Row Tint** (#18222a): table row hover and open-row band.
- **Hairline** (#26343e) and **Hairline Strong** (#3a4b58): every divider and border; strong for axes, table heads and control outlines.
- **Text** (#e9eef2), **Dim** (#a3b2bd) for guides and labels, **Faint** (#7d8e9a) for gridline values, placeholders and rank numerals.

### Named Rules
**The Printed Key Rule.** The radar ramp is never drawn without its key (RadarKey) naming what green and red mean; a categorical colour is never shown without a swatch-and-label legend.

**The Gold Means Nothing Rule.** Sunshine gold marks attention and the primary series, never good or bad. Judgement is carried only by the radar ramp and the state text colours.

**The One Source Rule.** Every colour lives in `lib/theme.ts` (mirrored as CSS variables in `index.css`); panels import, never invent.

## Typography
**Body Font:** Atkinson Hyperlegible Next (fallback Segoe UI, system-ui), self-hosted variable 200 to 800. Chosen for unambiguous letterforms at small dashboard sizes.
**Figure Font:** Atkinson Hyperlegible Mono (fallback Consolas, ui-monospace) with tabular numerals, for every number, axis tick, verdict code and value printed on a mark. Its slashed zero keeps ratings and contest IDs unambiguous.

### Hierarchy
- **Display** (700, 1.75rem, 1.2, -0.015em, balanced wrap; 1.5rem under 720px): the panel question, one per panel.
- **Headline** (700, 1.25rem, 1.3): a report finding's title.
- **Title** (700, 1.0625rem, 1.3): card titles; side-panel titles drop to 15px.
- **Body** (400, 15px, 1.55): base text; the outlook sentence sits at 16px (15px narrow) with bold for figures in the sentence.
- **Guide** (400, 14px, dim, max 78ch): the how-to-read line under every heading; 13.5px inside cards.
- **Label** (700, 12.5px to 13.5px): strip labels, table heads, reading names, key captions. Sentence case, no tracking, no uppercase.
- **Figure Headline** (mono 600, 2.25rem, 1, -0.02em): the outlook band's one number.
- **Figure** (mono 600, 1.75rem): reading values and report rank numerals.
- **Data** (mono 600, 14px; 11px in dense strips): values inside strip cells, on dots and at bar ends.

### Named Rules
**The Two Voices Rule.** Words are Atkinson Next; figures are Atkinson Mono. A number in a sentence may stay sans and bold, but a number that is read as data is always mono and tabular.

## Layout
Content is centred in a wrap of `min(1320px, 100% - 48px)`. Pages start 28px below the shell and end with 72px of air. Panels stack: panel head (heading + guide, optional sample flag) with 18px below, outlook band with 20px below, then content.

Wide panels use a split grid: main column `minmax(0, 1fr)` plus a 300px aside with 20px gap; the aside is sticky at 132px and holds keys and secondary facts. Below 1080px the aside drops beneath and becomes an auto-fit grid of 260px minimum columns.

Meteogram rows are a two-column grid: a fixed 188px label column and the strip body, with columns repeated `--n` times at 4px gaps (2px when dense, over 14 columns). Rows are separated by a hairline; the shared axis row closes the group with a strong hairline. Under 720px the label column stacks above the strip and the axis label hides.

Spacing rhythm is 4/8/12/16/20, with 20px the standard gap between cards and blocks. Breakpoints observed: 1080px (split collapses), 900px (tab row and identity stack), 720px (narrow: shell unsticks, tabs become bordered buttons, strip labels stack, bar list collapses). Prints to A4 with 14mm margins.

## Elevation & Depth
Flat. Depth comes from tonal slate steps (ground, surface, raised, shell) and 1px hairlines, never from shadow. The single shadow in the system is the chart tooltip (`0 10px 28px rgba(0,0,0,.45)`), which genuinely floats over data. The open mistake row uses an inset 1px gold ring, not a lift.

### Named Rules
**The No Glow Rule.** No glows, no coloured shadows, no decorative gradients. The only gradients are the radar key's discrete steps, the loading shimmer, and functional hatching on unsolved contest segments.

## Shapes
Gentle, uniform corners: 8px on every panel (cards, side panels, outlook band, readings, empty state, skeleton); 6px on controls (buttons, handle input, narrow tabs, objective box); 4px on chips, strip cells, verdicts, the key bar and bar-list rows; 2 to 3px on bar marks, tracks and swatches; pill (999px) only for demo-handle chips, status pills and the progress bar. Borders are 1px solid hairlines; dashed hairlines mark absence (empty cells, empty state) and reference lines.

## Components

### Buttons
Compact and decisive. **Primary** (Analyse, Open the report): gold fill, gold-ink text, 700 weight, 14px, 8px 16px, 6px radius; hover #f7d27a, active #d9a93b; disabled 55% opacity with a progress cursor. **Quiet**: transparent with a strong-hairline border, text colour, 500 weight; hover turns the border gold. Transitions are 150ms on the house ease.

### Handle input
Ground-coloured well with a strong hairline, 8px 12px, 6px radius, visible 12px dim label above. Hover border #50677a; focus border gold.

### Demo handle chips
Pill buttons, 3px 10px, 13px text, strong-hairline border; hover border gold; the active handle (`aria-pressed`) fills Sunshine Deep with a gold border and Sunshine Ink text.

### Tabs
Text tabs on the shell, dim 14.5px, with a 3px bottom border that turns gold and a 700 weight on the selected tab. Under 720px they wrap as 6px-radius bordered buttons, selected filled Sunshine Deep.

### Cards and side panels
Slate surface, hairline border, 8px radius, 18px 20px 20px padding (side panels 16px). Card head: title and guide on the left, an optional right-hand fact on the right.

### Outlook band (signature)
The answer before the chart. A full-width band toned by its state: border mixes 55% of the tone into the hairline, fill mixes 12% of the tone into the surface. Large mono figure with a small dim unit, then the sentence (flex 1 1 380px, max 82ch). Tones: neutral (gold), calm, watch, severe.

### Meteogram (signature)
Strips that share one axis: LineStrip (polyline with 11px ringed dots and printed values, dashed gridlines with faint mono ticks, optional dashed reference line), BarStrip (diverging bars around a zero hairline, values at bar ends), CellStrip (40px coloured cells with mono values; dashed empty cell with an em dash for no data). Values are printed on marks when there are 14 or fewer columns (24 for bars) and hidden under 720px.

### Radar key and legends
RadarKey: a caption, five 22px steps (optionally labelled with mono ranges) in a 4px-radius bar, low and high words beneath. Swatch legends: 11px rounded squares, 16px line or dashed swatches, 13px dim labels.

### Bar list (Mistakes)
Rows of name and description, a 14px raised track with a cause-coloured bar, and a right-aligned mono value. Rows are buttons: hover Row Tint, expanded #1d2a33 with an inset 1px gold ring, opening evidence beneath.

### Tables
Sans 12.5px dim heads over a strong hairline, 11px 12px cells over hairlines, numbers right-aligned mono with units in the head's small line. Row hover and open rows use Row Tint; a disclosure chevron rotates 90 degrees and turns gold when open.

### Verdict chips
Mono 11.5px, 600, 2px 6px, 4px radius, 1px border: accepted on green (#14271d, border #2f6447), failures on red (#2a1517, border #6b2c2f). Abbreviated code with the full verdict in the title.

### Report finding
A 56px faint mono rank numeral beside a headline, dim statistic (max 78ch), a hairline-ruled list of evidence links to submissions, and a practice objective box (green ground, calm-text label).

### States
Sample-data flag: Sunshine Deep pill-ish badge with #6b5520 border. Empty: dashed strong-hairline box with a bold title and dim explanation. Loading: shimmer skeletons and a 3px gold progress slider. Panels enter with a 240ms 6px rise. Focus everywhere is a 2px gold outline at 2px offset. Reduced motion collapses all animation and transition.

## Do's and Don'ts

### Do:
- **Do** open every panel with the question as Display, a Guide line, and an Outlook band carrying one mono figure before any chart.
- **Do** align related series as meteogram strips on one shared axis with a 188px label column.
- **Do** print the RadarKey wherever the five-step ramp (#2f7a52 to #c23a40) colours anything.
- **Do** set every figure that is read as data in Atkinson Hyperlegible Mono with tabular numerals.
- **Do** take cause colours from `causeColor(tag)` so a tag keeps its hue on every panel.
- **Do** use gold-ink (#1d1405) for any text on Sunshine Gold.
- **Do** separate with 1px hairlines (#26343e, strong #3a4b58) and keep panel corners at 8px.

### Don't:
- **Don't** use gold to mean good or bad; judgement belongs to the radar ramp and state text colours.
- **Don't** build KPI-card-plus-chart grids or ship a chart without a title question, labelled axis and reading guide.
- **Don't** add shadows, glows or decorative gradients; the tooltip shadow is the only one.
- **Don't** reintroduce mint-on-navy or a light theme; the dark slate world is pinned.
- **Don't** add uppercase eyebrows or kicker labels above headings; the panel question is the opener.
- **Don't** invent a hex in a panel; add it to `lib/theme.ts` first.
- **Don't** rely on colour alone: every coloured cell prints its value and every hue has a labelled key.
