// Builds everything the browser needs into static/dist, with no third-party requests at runtime.
import { copyFileSync, mkdirSync } from "node:fs";
import { spawnSync } from "node:child_process";

mkdirSync("static/dist", { recursive: true });
copyFileSync("node_modules/htmx.org/dist/htmx.min.js", "static/dist/htmx.min.js");
copyFileSync("frontend/app.js", "static/dist/app.js");
const css = spawnSync(
  "node_modules/.bin/tailwindcss",
  ["-i", "frontend/app.css", "-o", "static/dist/app.css", "--minify"],
  { stdio: "inherit" },
);
process.exit(css.status ?? 1);
