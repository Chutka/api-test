import { defineConfig } from "@playwright/test";

/**
 * API-only Playwright config. Point `API_BASE_URL` at a running instance of the
 * app (default http://127.0.0.1:8000). Start the server first, e.g.:
 *   uv run uvicorn app.main:app --reload
 */
export default defineConfig({
  testDir: "./tests",
  reporter: [["list"]],
  use: {
    baseURL: process.env.API_BASE_URL ?? "http://127.0.0.1:8000",
    extraHTTPHeaders: { "Content-Type": "application/json" },
  },
});
