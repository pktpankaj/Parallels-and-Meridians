import { defineConfig } from "@playwright/test";

// Needs a running server with demo data. See README.md, "Browser tests".
const chrome = { channel: process.env.E2E_CHANNEL ?? "chrome" };
export default defineConfig({
  testDir: "tests/e2e",
  timeout: 30_000,
  workers: 6,
  reporter: "list",
  use: { baseURL: process.env.E2E_URL ?? "http://127.0.0.1:8000", locale: "en-GB", ...chrome },
  projects: [
    { name: "setup", testMatch: /auth\.setup\.ts/ },
    { name: "desktop", testMatch: /(shell|a11y|journey|review)\.spec\.ts/, dependencies: ["setup"], use: { viewport: { width: 1440, height: 900 } } },
    { name: "tablet", testMatch: /(shell|a11y)\.spec\.ts/, dependencies: ["setup"], use: { viewport: { width: 820, height: 1180 }, hasTouch: true } },
    { name: "mobile", testMatch: /(shell|a11y|review)\.spec\.ts/, dependencies: ["setup"], use: { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true } },
  ],
});
