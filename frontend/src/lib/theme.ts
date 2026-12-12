// One place for every colour, scale and number format the dashboard uses.
// Nothing else in the app is allowed to invent a colour.

/** Primary categorical set — used for series, never for more than 5 at once. */
export const colors = ["#61e4c3", "#8baeff", "#fac574", "#bc97fc", "#ff828c"];

/** Sequential ramp, dark → accent. Used for ranked bars. */
export const ramp = ["#24505a", "#277375", "#329e92", "#46beaa", colors[0]];

/**
 * Twelve visually distinct hues, one per mistake tag. The five-colour set
 * above wraps around after five, which made the mistake-mix bars unreadable;
 * this is wide enough that every tag keeps its own hue.
 */
export const categorical = [
  "#61e4c3",
  "#8baeff",
  "#fac574",
  "#bc97fc",
  "#ff828c",
  "#5ad1e8",
  "#c2e06b",
  "#ff9ad5",
  "#ff9f6e",
  "#9aa6d8",
  "#7ddba0",
  "#e0c583",
];

/** Stable colour for a mistake tag, consistent across every panel. */
export function tagColor(tag: string, order: string[]) {
  const i = order.indexOf(tag);
  return categorical[(i < 0 ? order.length : i) % categorical.length];
}

export const good = colors[0];
export const bad = colors[4];
export const warn = colors[2];
export const muted = "#96a9bf";

export const axis = {
  stroke: muted,
  fontSize: 12,
  tickLine: false,
  axisLine: false,
};

export const grid = { vertical: false, stroke: "#243244", strokeDasharray: "3 6" };

export const tip = {
  background: "#152334",
  border: "1px solid #405166",
  borderRadius: 8,
  boxShadow: "0 12px 30px rgba(0,0,0,.45)",
  fontSize: 13,
};

export const tipLabel = { color: "#eef3fb", fontWeight: 600 };

export const pct = (v: number) => Math.round((v ?? 0) * 100) + "%";
export const pct1 = (v: number) => ((v ?? 0) * 100).toFixed(1) + "%";
export const signed = (v: number) => (v > 0 ? "+" : "") + v.toFixed(0);

/** 12345 → "12,345". Keeps big submission counts readable. */
export const num = (v: number | null | undefined) =>
  v == null ? "—" : v.toLocaleString("en-US");

/** Minutes as "48 min" or "1h 12m" — never a raw second count. */
export function minutes(v: number | null | undefined) {
  if (v == null || !isFinite(v)) return "—";
  const m = Math.round(v);
  return m < 60 ? m + " min" : Math.floor(m / 60) + "h " + (m % 60) + "m";
}

/** Unix seconds → "Mar 2024". */
export function monthYear(seconds: number) {
  return new Date(seconds * 1000).toLocaleDateString("en-US", {
    month: "short",
    year: "numeric",
  });
}

/** Unix seconds → "12 Mar 2024". */
export function fullDate(seconds: number) {
  return new Date(seconds * 1000).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

/** Codeforces rank → the colour Codeforces itself uses, so it reads as familiar. */
export function rankColor(rank?: string | null) {
  const r = (rank || "").toLowerCase();
  if (r.includes("legendary")) return "#ff6b6b";
  if (r.includes("international grandmaster")) return "#ff6b6b";
  if (r.includes("grandmaster")) return "#ff8a8a";
  if (r.includes("master")) return "#ffbd6b";
  if (r.includes("candidate")) return "#d79bff";
  if (r.includes("expert")) return "#8baeff";
  if (r.includes("specialist")) return "#61e4c3";
  if (r.includes("pupil")) return "#8fe06a";
  if (r.includes("newbie")) return muted;
  return muted;
}

/** Drop the Codeforces "*" prefix on meta tags like "*special" when displaying. */
export const topicLabel = (t: string) => (t.startsWith("*") ? t.slice(1) : t);

/** Thin dense categorical axes down to at most `max` labels. */
export function tickInterval(count: number, max = 12) {
  return Math.max(0, Math.ceil(count / max) - 1);
}
