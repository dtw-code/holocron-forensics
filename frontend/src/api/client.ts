import { fixtures } from "./fixtures";
import type { Dashboard, Endpoint } from "./types";
const base = (import.meta.env.VITE_API_BASE || "http://localhost:8000").replace(
  /\/$/,
  "",
);
const keys = Object.keys(fixtures) as Endpoint[];
export const samples = Object.fromEntries(
  keys.map((k) => [k, { data: fixtures[k], stale: true }]),
) as Dashboard;

async function request(path: string, options?: RequestInit) {
  const response = await fetch(base + "/api/" + path, {
    signal: AbortSignal.timeout(15000),
    ...options,
  });
  if (!response.ok) throw Error(String(response.status));
  return response;
}

export async function analyse(handle: string): Promise<Dashboard> {
  if (import.meta.env.VITE_USE_FIXTURES === "1") return samples;
  // Cached endpoints may still work if ingest is unavailable.
  await request("ingest", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ handle }),
  }).catch(() => null);
  const results = await Promise.allSettled(
    keys.map(async (k) => {
      const data = await (
        await request(k + "/" + encodeURIComponent(handle))
      ).json();
      if (
        typeof data?.handle !== "string" ||
        Object.entries(fixtures[k]).some(([name, value]) =>
          Array.isArray(value) ? !Array.isArray(data[name]) : !(name in data),
        )
      )
        throw Error("Invalid response");
      return { data, stale: false };
    }),
  );
  return Object.fromEntries(
    results.map((result, i) => [
      keys[i],
      result.status === "fulfilled" ? result.value : samples[keys[i]],
    ]),
  ) as Dashboard;
}
