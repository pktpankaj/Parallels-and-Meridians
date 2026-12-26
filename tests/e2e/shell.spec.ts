import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { noSidewaysScroll, state, watch } from "./helpers";

test.use({ storageState: state("owner") });

test("navigation suits the screen size", async ({ page }, info) => {
  const clean = watch(page);
  await page.goto("/");
  const size = info.project.name;
  await expect(page.locator(".rail")).toBeVisible({ visible: size === "desktop" });
  await expect(page.locator(".rail-mini")).toBeVisible({ visible: size === "tablet" });
  await expect(page.locator(".bottom-nav")).toBeVisible({ visible: size === "mobile" });
  if (size === "desktop") {
    await page.getByLabel("Collapse navigation").click();
    await expect(page.getByLabel("Expand navigation")).toBeFocused();
    await page.reload();
    await expect(page.locator(".rail")).toBeHidden();
    await page.getByLabel("Expand navigation").click();
    await page.locator('.rail details[data-group="commercial"] summary').click();
    await page.locator(".rail").getByRole("link", { name: /CRM/ }).click();
  } else {
    if (size === "tablet") await page.locator('.rail-mini [data-group="commercial"]').click();
    else {
      await page.getByRole("button", { name: "Menu" }).click();
      await page.locator('#nav-sheet details[data-group="commercial"] summary').click();
    }
    await page.locator("#nav-sheet").getByRole("link", { name: /CRM/ }).click();
  }
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("CRM");
  await expect(page.getByText("planned and not built yet")).toBeVisible();
  clean();
});

test("command palette works by keyboard", async ({ page }) => {
  const clean = watch(page);
  await page.goto("/");
  await page.keyboard.press("ControlOrMeta+k");
  const box = page.locator("#palette input");
  await expect(box).toBeFocused();
  await box.fill("inven");
  await expect(page.locator("#palette [data-stop]")).toHaveCount(2); // the screen and module M24
  await page.keyboard.press("ArrowDown");
  await expect(page.locator("#palette [data-stop]").first()).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/inventory/);
  await page.keyboard.press("ControlOrMeta+k");
  await box.fill("breakpoint");
  await expect(page.locator("#palette [data-stop]")).toHaveCount(1);
  await page.keyboard.press("Enter"); // straight from the search box
  await expect(page).toHaveURL(/breakpoints/);
  clean();
});

test("inventory filters, opens details and goes back", async ({ page }) => {
  const clean = watch(page);
  await page.goto("/platform/inventory/");
  await page.getByLabel("Search", { exact: true }).fill("dispatch");
  await expect(page).toHaveURL(/q=dispatch/);
  await expect(page.locator("#grid tbody tr")).toHaveCount(6);
  await page.getByRole("button", { name: "Dispatch command center" }).click();
  await expect(page.locator("#drawer")).toContainText("Planning & Dispatch");
  const { violations } = await new AxeBuilder({ page }).include("#drawer").analyze();
  expect(violations.map((v) => v.id)).toEqual([]);
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Dispatch command center" })).toBeFocused();
  await page.goBack();
  await expect(page.getByLabel("Search", { exact: true })).toHaveValue("");
  await page.getByRole("button", { name: "Sign in", exact: true }).click(); // still interactive
  await expect(page.locator("#drawer")).toContainText("Authentication & Identity");
  await noSidewaysScroll(page);
  clean();
});

test("appearance choice is kept", async ({ page }) => {
  await page.goto("/");
  await page.locator(".topbar .menu > summary").click();
  await page.getByLabel("Dark", { exact: true }).check();
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-scheme", "dark");
  const background = await page.evaluate(() => getComputedStyle(document.documentElement).backgroundColor);
  expect(background).toBe("rgb(15, 24, 41)");
});

test("offline shows a safe page and caches nothing private", async ({ page, context }) => {
  await page.goto("/");
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => true));
  await expect.poll(() => page.evaluate(() => !!navigator.serviceWorker.controller)).toBe(true);
  await context.setOffline(true);
  await expect(page.getByText("You are offline. What you see")).toBeVisible();
  await page.goto("/activity/");
  await expect(page.getByRole("heading", { name: "You are offline" })).toBeVisible();
  const cached = await page.evaluate(async () => {
    const names = await caches.keys();
    const keys = await Promise.all(names.map(async (n) => (await caches.open(n)).keys()));
    return keys.flat().map((r) => new URL(r.url).pathname).sort();
  });
  expect(cached).toEqual(["/offline/", "/static/dist/app.css", "/static/dist/app.js", "/static/dist/htmx.min.js"]);
  await context.setOffline(false);
});
