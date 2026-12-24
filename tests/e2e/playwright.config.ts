import { defineConfig } from "@playwright/test";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

// Browser E2E (SYS01/UI01-03): real Chrome -> Vite preview (built SPA, /api proxy)
// -> uvicorn backend -> temporary SQLite, with the deterministic fake AI provider.
const root = resolve(__dirname, "../..");
const python = process.env.PYTHON ?? join(root, ".venv/bin/python");
const dbDir = mkdtempSync(join(tmpdir(), "lumen-e2e-"));
const webOrigin = "http://127.0.0.1:4173";

export default defineConfig({
  testDir: ".",
  timeout: 30_000,
  retries: 0,
  reporter: [["list"]],
  use: {
    baseURL: webOrigin,
    channel: process.env.PW_CHANNEL ?? "chrome",
    trace: "off",
  },
  webServer: [
    {
      command: `${python} -m uvicorn app.main:create_app_from_env --factory --host 127.0.0.1 --port 8000 --no-access-log`,
      cwd: join(root, "backend"),
      url: "http://127.0.0.1:8000/api/health",
      reuseExistingServer: false,
      env: {
        APP_ENV: "test",
        APP_ORIGIN: webOrigin,
        DATABASE_URL: `sqlite:///${join(dbDir, "e2e.db")}`,
        CHATBOT_PROFILE: "general",
        AI_PROVIDER: "fake",
        COOKIE_SECURE: "false",
      },
    },
    {
      command: "npx vite preview --host 127.0.0.1 --port 4173 --strictPort",
      cwd: join(root, "frontend"),
      url: webOrigin,
      reuseExistingServer: false,
    },
  ],
});
