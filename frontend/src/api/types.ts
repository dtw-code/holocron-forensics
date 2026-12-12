import type { fixtures } from "./fixtures";
export type Responses = typeof fixtures;
export type Endpoint = keyof Responses;
export type Dashboard = {
  [K in Endpoint]: { data: Responses[K]; stale: boolean };
};
