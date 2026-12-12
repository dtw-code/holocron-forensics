import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "node:path";

// `fs.allow` is the one non-obvious line here: src/api/fixtures.ts imports
// ../../fixtures/*.json, which lives OUTSIDE the Vite root, and the dev server
// blocks that by default. Without it P3's fixture fallback 404s in dev only.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    fs: { allow: [path.resolve(__dirname, ".."), path.resolve(__dirname)] },
  },
  resolve: {
    alias: { "@": path.resolve(__dirname, "src") },
  },
});
