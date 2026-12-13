// Forensics visual system: a forecast bulletin for contest habits.
// Every colour the dashboard uses lives here. Nothing else invents one.

/** Ink and ground, mirrored as CSS variables in index.css. */
export const ink = {
  ground: "#0f1519",
  surface: "#151d23",
  raised: "#1b252d",
  line: "#26343e",
  lineStrong: "#3a4b58",
  text: "#e9eef2",
  dim: "#a3b2bd",
  faint: "#7d8e9a",
};

/** Primary series (sunshine) and secondary series (sky). */
export const sun = "#f2c14e";
export const sky = "#7cb8e6";

/**
 * The radar ramp. It always means "how much trouble": green is calm, red is
 * severe. It is never used without its printed key.
 */
export const radar = ["#2f7a52", "#7d9438", "#c2912c", "#d0652e", "#c23a40"];
export const radarText = ["#e9f6ee", "#f4f6e4", "#1d1405", "#1f0c03", "#fff1f1"];

/** 0..1 trouble → ramp step. */
export function troubleStep(v: number) {
  const x = Math.min(1, Math.max(0, isFinite(v) ? v : 0));
  return Math.min(radar.length - 1, Math.floor(x * radar.length));
}
export const trouble = (v: number) => radar[troubleStep(v)];
export const troubleInk = (v: number) => radarText[troubleStep(v)];

/** Text-safe versions of the state colours, for words on the slate ground. */
export const stateText = { good: "#7fd3a2", watch: "#e6c27a", bad: "#ff9a94" };
export const rowTint = "#18222a";

export const good = radar[0];
export const bad = radar[4];
export const warn = radar[2];

/**
 * One hue per mistake cause, stable across every panel. Twelve tags,
 * twelve hues, chosen to stay apart on the slate ground.
 */
export const categorical = [
  "#b99cf0", // lilac
  "#5fcfc0", // teal
  "#e78fbf", // rose
  "#8fa3f0", // periwinkle
  "#c9b98a", // sand
  "#c07ab8", // mauve
  "#3f9c92", // deep teal
  "#6d7fd6", // indigo
  "#f0b8d0", // blush
  "#9a8fc0", // heather
  "#d6c7a8", // linen
  "#7d8e9a", // slate
];
// Cause hues deliberately avoid sun, sky and the radar ramp's greens, ambers
// and reds, so a cause colour is never mistaken for a series or a trouble level.

export function tagColor(tag: string, order: string[]) {
  const i = order.indexOf(tag);
  return categorical[(i < 0 ? order.length : i) % categorical.length];
}

/** Canonical tag order so a cause keeps its hue on every panel. */
export const TAG_ORDER = [
  "MISREAD_STATEMENT",
  "COMPLEXITY_TLE",
  "EDGE_CASE_BOUNDARY",
  "WRONG_ALGORITHM_CHOICE",
  "SLOW_IMPLEMENTATION",
  "MEMORY_BLOWUP",
  "GIVE_UP_ABANDONED",
  "PATCH_LOOP",
  "OVERFLOW_SUSPECTED",
  "RUNTIME_INDEX_ERROR",
  "INTERACTIVE_FLUSH",
  "COMPILE_HASTE",
];
export const causeColor = (tag: string) => tagColor(tag, TAG_ORDER);

/** Plain-language meaning of each cause, from the classifier's own rules. */
export const CAUSE_HELP: Record<string, string> = {
  MISREAD_STATEMENT: "Wrong answer on test 1 or 2: the idea didn't match the problem.",
  COMPLEXITY_TLE: "Time limit exceeded: the algorithm was too slow for the input size.",
  EDGE_CASE_BOUNDARY: "Wrong answer after passing 5+ tests: a boundary case broke it.",
  WRONG_ALGORITHM_CHOICE: "Several different failure verdicts on one problem: the approach itself was off.",
  SLOW_IMPLEMENTATION: "Solved, but slower than 75% of your own solves at that rating.",
  MEMORY_BLOWUP: "Memory limit exceeded, or over 220 MB used.",
  GIVE_UP_ABANDONED: "Failed at least once, then never solved it.",
  PATCH_LOOP: "Three or more failed tries, each within 4 minutes of the last.",
  OVERFLOW_SUSPECTED: "Late wrong answer on a math problem rated 1400+: likely integer overflow.",
  RUNTIME_INDEX_ERROR: "Runtime error: out-of-bounds index, division by zero or deep recursion.",
  INTERACTIVE_FLUSH: "Idleness limit on an interactive problem: output wasn't flushed.",
  COMPILE_HASTE: "Compilation error: submitted without compiling locally.",
};

export const axisTick = { fill: ink.dim, fontSize: 12 };

export const tip = {
  background: ink.raised,
  border: "1px solid " + ink.lineStrong,
  borderRadius: 8,
  boxShadow: "0 10px 28px rgba(0,0,0,.45)",
  fontSize: 13,
  color: ink.text,
};
export const tipLabel = { color: ink.text, fontWeight: 700 };

export const pct = (v: number) => Math.round((v ?? 0) * 100) + "%";
export const signed = (v: number) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(0);

/** 12345 → "12,345". */
export const num = (v: number | null | undefined) =>
  v == null || !isFinite(v) ? "—" : v.toLocaleString("en-US");

/** Minutes as "48 min" or "1h 12m". */
export function minutes(v: number | null | undefined) {
  if (v == null || !isFinite(v)) return "—";
  if (v > 0 && v < 1) return "<1 min";
  const m = Math.round(v);
  return m < 60 ? m + " min" : Math.floor(m / 60) + "h " + (m % 60) + "m";
}

export function monthYear(seconds: number) {
  return new Date(seconds * 1000).toLocaleDateString("en-US", { month: "short", year: "numeric" });
}

export function fullDate(seconds: number) {
  return new Date(seconds * 1000).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

/** "2025-12" → "Dec 2025". */
export function monthLabel(key: string) {
  const [y, m] = key.split("-").map(Number);
  if (!y || !m) return key;
  return new Date(Date.UTC(y, m - 1, 1)).toLocaleDateString("en-US", {
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

/** Codeforces rank zones, so the rating chart reads like a forecast map. */
export const RANK_ZONES = [
  { name: "Newbie", lo: 0, hi: 1199, color: "#8b949c" },
  { name: "Pupil", lo: 1200, hi: 1399, color: "#77c25b" },
  { name: "Specialist", lo: 1400, hi: 1599, color: "#4fc0b0" },
  { name: "Expert", lo: 1600, hi: 1899, color: "#6f9cf0" },
  { name: "Candidate Master", lo: 1900, hi: 2099, color: "#c58bf0" },
  { name: "Master", lo: 2100, hi: 2299, color: "#f0b04f" },
  { name: "International Master", lo: 2300, hi: 2399, color: "#f0954f" },
  { name: "Grandmaster", lo: 2400, hi: 2599, color: "#f06a5f" },
  { name: "International GM", lo: 2600, hi: 2999, color: "#ef4f4f" },
  { name: "Legendary GM", lo: 3000, hi: 4999, color: "#ff3b3b" },
];

export function rankColor(rank?: string | null) {
  const r = (rank || "").toLowerCase();
  if (r.includes("legendary")) return RANK_ZONES[9].color;
  if (r.includes("international grandmaster")) return RANK_ZONES[8].color;
  if (r.includes("grandmaster")) return RANK_ZONES[7].color;
  if (r.includes("international master")) return RANK_ZONES[6].color;
  if (r.includes("candidate")) return RANK_ZONES[4].color;
  if (r.includes("master")) return RANK_ZONES[5].color;
  if (r.includes("expert")) return RANK_ZONES[3].color;
  if (r.includes("specialist")) return RANK_ZONES[2].color;
  if (r.includes("pupil")) return RANK_ZONES[1].color;
  return ink.dim;
}

/** Drop the Codeforces "*" prefix on meta tags like "*special". */
export const topicLabel = (t: string) => (t.startsWith("*") ? t.slice(1) : t);

/** "1992D" → Codeforces problem URL. */
export function problemUrl(key: string) {
  const m = /^(\d+)([A-Z]\d?)$/i.exec(key);
  return m ? `https://codeforces.com/problemset/problem/${m[1]}/${m[2]}` : undefined;
}

/** "1000-1199" → "1000–1199". */
export const bandLabel = (b: string) => b.replace("-", "–");

export const capitalise = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
