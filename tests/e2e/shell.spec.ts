import AxeBuilder from "@axe-core/playwright";
import { expect, test, type BrowserContext, type Page } from "@playwright/test";
import { noSidewaysScroll, signIn, state, switchTo, watch } from "./helpers";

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

const cachedBodies = (page: Page) =>
  page.evaluate(async () => {
    const found: Record<string, string> = {};
    for (const name of await caches.keys()) {
      const cache = await caches.open(name);
      for (const request of await cache.keys())
        found[new URL(request.url).pathname] = await (await cache.match(request))!.text();
    }
    return found;
  });
const PUBLIC_CACHE = ["/offline/", "/static/dist/app.css", "/static/dist/app.js", "/static/dist/htmx.min.js"];

test("the offline page is public and the same for everyone", async ({ browser }, info) => {
  const fresh = (storageState?: Awaited<ReturnType<BrowserContext["storageState"]>>) =>
    browser.newContext({ ...info.project.use, storageState });
  const controlled = (page: Page) =>
    expect.poll(() => page.evaluate(() => !!navigator.serviceWorker.controller)).toBe(true);

  // Installed by someone who is not signed in: this is the reference.
  const session = await fresh();
  const first = await session.newPage();
  await first.goto("/sign-in/");
  await controlled(first);
  const reference = await cachedBodies(first);
  expect(Object.keys(reference).sort()).toEqual(PUBLIC_CACHE);

  // Leave a private notification waiting, then install in a new browser that is signed in.
  await signIn(first, "owner", "Harbour Supply Group");
  const token = await first.locator('input[name="csrfmiddlewaretoken"]').first().inputValue();
  const organization = (await (await first.request.get("/api/v1/context")).json()).organization.id;
  const context = await fresh(await session.storageState());
  const page = await context.newPage();
  await page.goto("/healthz"); // Same origin, but nothing is installed from here.
  await page.evaluate(async () => {
    await (await caches.open("pnm-dev")).put("/offline/", new Response("Harbour, from an old release"));
  });
  const refused = await page.request.post("/platform/inventory/views/", {
    form: { csrfmiddlewaretoken: token, acting_organization: organization, name: "" },
    maxRedirects: 0,
  });
  expect(refused.status()).toBe(302);
  await page.goto("/");
  await expect(page.locator("#toasts")).toContainText("Give the view a name");
  await controlled(page);
  await expect.poll(() => page.evaluate(() => caches.has("pnm-dev"))).toBe(false);
  expect(await cachedBodies(page)).toEqual(reference);
  const body = reference["/offline/"];
  expect(body).toContain("You are offline");
  expect(body).not.toContain(organization);
  expect(body).not.toMatch(/csrf|theme\.css|id="messages"/i);

  await switchTo(page, "Atelier Field Services");
  expect(await cachedBodies(page)).toEqual(reference);
  await context.setOffline(true);
  await expect(page.getByText("You are offline. What you see")).toBeVisible();
  await page.goto("/activity/");
  await expect(page.getByRole("heading", { name: "You are offline" })).toBeVisible();
  await context.setOffline(false);

  await page.goto("/");
  await page.locator(".topbar .menu > summary").click();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/sign-in/);
  expect(await cachedBodies(page)).toEqual(reference);
  await signIn(page, "member");
  expect(await cachedBodies(page)).toEqual(reference);
});
