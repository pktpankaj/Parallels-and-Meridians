// Regressions from the independent M01 review: delegation focus, grid state and locked shortcuts.
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { signIn, state, watch } from "./helpers";

const drawer = (page: Page) => page.locator("#drawer");
const focused = (page: Page) =>
  page.evaluate(() => {
    const el = document.activeElement as HTMLElement;
    return { tag: el.tagName, text: el.textContent?.trim() ?? "", id: el.id, inDrawer: !!el.closest("#drawer") };
  });
async function tabTo(page: Page, name: string) {
  for (let i = 0; i < 25; i++) {
    await page.keyboard.press("Tab");
    if ((await focused(page)).text === name) return;
  }
  throw new Error(`${name} cannot be reached with Tab`);
}
async function openFromStudio(page: Page) {
  await page.goto("/platform/design/");
  await page.locator("#accent").fill("#334488");
  await page.locator("#density").selectOption("compact");
  await page.getByRole("button", { name: "Delegate this" }).focus();
  await page.keyboard.press("Enter");
  await expect(drawer(page).locator("#d-accent")).toBeVisible();
}

test.describe("delegation from the studio", () => {
  test.use({ storageState: state("owner") });

  test("takes the values on screen and keeps focus, by keyboard only", async ({ page }) => {
    const clean = watch(page);
    await openFromStudio(page);
    await expect(drawer(page).locator("#d-accent")).toHaveValue("#334488");
    await expect(drawer(page).locator("#d-density")).toHaveValue("compact");
    await expect(page.getByRole("dialog", { name: "Refresh our brand colour" })).toBeVisible();
    await expect.poll(() => focused(page)).toMatchObject({ tag: "H2", inDrawer: true });

    await tabTo(page, "See the plan");
    await page.keyboard.press("Enter");
    await expect(page.getByRole("dialog", { name: "Proposed plan" })).toBeVisible();
    await expect.poll(() => focused(page)).toMatchObject({ tag: "H2", text: "Proposed plan" });
    await expect(drawer(page).locator(".facts")).toContainText("#334488");
    await expect(drawer(page).locator(".facts")).toContainText("Compact");
    const { violations } = await new AxeBuilder({ page }).include("#drawer").analyze();
    expect(violations.map((v) => v.id)).toEqual([]);

    await tabTo(page, "Back");
    await page.keyboard.press("Enter");
    await expect(drawer(page).locator("#d-accent")).toHaveValue("#334488");
    await expect.poll(() => focused(page)).toMatchObject({ tag: "H2", inDrawer: true });
    await page.keyboard.press("Escape");
    await expect(page.getByRole("button", { name: "Delegate this" })).toBeFocused();
    clean();
  });

  test("points at the field that needs fixing", async ({ page }) => {
    await openFromStudio(page);
    const field = drawer(page).locator("#d-accent");
    await field.fill("#123");
    await tabTo(page, "See the plan");
    await page.keyboard.press("Enter");
    await expect(field).toHaveAttribute("aria-invalid", "true");
    await expect(field).toBeFocused();
    await expect(field).toHaveAccessibleDescription(/#/);
    await expect(field).toHaveValue("#123");
  });

  for (const [kind, answer] of [["lost connection", null], ["server error", 500]] as const) {
    test(`reports a ${kind} inside the dialog`, async ({ page }) => {
      await openFromStudio(page);
      await page.route("**/agents/plan/", (r) => (answer ? r.fulfill({ status: answer }) : r.abort()));
      await tabTo(page, "See the plan");
      await page.keyboard.press("Enter");
      await expect(drawer(page).getByRole("alert")).toHaveText(/did not work|offline/);
      expect((await focused(page)).inDrawer).toBe(true);
      await page.unroute("**/agents/plan/");
      await page.keyboard.press("Enter");
      await expect(page.getByRole("dialog", { name: "Proposed plan" })).toBeVisible();
      await expect(drawer(page).locator(".dialog-alert")).toBeEmpty();
    });
  }

  test("contrast preview refuses an incomplete colour", async ({ page }) => {
    await page.goto("/platform/design/");
    const accent = page.locator("#accent");
    await accent.fill("#123");
    await accent.press("Tab");
    await expect(accent).toHaveAttribute("aria-invalid", "true");
    await expect(accent).toHaveAccessibleDescription(/#/);
    await expect(accent).toHaveValue("#123");
    await expect(page.locator("#contrast")).not.toContainText("This colour works");
    await expect(page.locator("#contrast table")).toHaveCount(0);
    await accent.fill("#2F7D6B");
    await accent.press("Tab");
    await expect(page.locator("#contrast")).toContainText("This colour works");
    await expect(accent).not.toHaveAttribute("aria-invalid", "true");
  });
});

test.describe("inventory grid", () => {
  test.use({ storageState: state("owner") });

  test("every tab stop can be seen", async ({ page }) => {
    await page.goto("/platform/inventory/");
    const narrow = page.viewportSize()!.width < 768;
    await page.locator("#q").focus();
    for (let i = 0; i < 14; i++) {
      await page.keyboard.press("Tab");
      const inHeader = await page.evaluate(() => !!document.activeElement?.closest("thead"));
      if (narrow) expect(inHeader).toBe(false);
    }
    await expect(page.getByLabel("Sort by")).toBeVisible();
    await expect(page.getByLabel("Order")).toBeVisible();
  });

  test("keeps the order through filters and history", async ({ page }) => {
    await page.goto("/platform/inventory/");
    if (page.viewportSize()!.width >= 768) {
      const header = page.locator("thead").getByRole("link", { name: "Screen" });
      await header.focus();
      await page.keyboard.press("Enter");
      await expect(page).toHaveURL(/sort=screen&dir=asc/);
      await expect(page.locator("thead").getByRole("link", { name: "Screen" })).toBeFocused();
      await page.keyboard.press("Enter");
    } else {
      await page.getByLabel("Sort by").selectOption("screen");
      await expect(page).toHaveURL(/sort=screen/);
      await page.getByLabel("Order").selectOption("desc");
    }
    await expect(page).toHaveURL(/sort=screen.*dir=desc/);
    await expect(page.getByLabel("Sort by")).toHaveValue("screen");
    await expect(page.getByLabel("Order")).toHaveValue("desc");
    await page.locator("#group").selectOption("operations");
    await expect(page).toHaveURL(/group=operations/);
    await expect(page).toHaveURL(/sort=screen.*dir=desc/);
    const names = await page.locator("#grid tbody .row-link").allInnerTexts();
    const lower = names.map((n) => n.toLowerCase());
    expect(lower).toEqual([...lower].sort().reverse());
    await page.goBack();
    await expect(page.locator("#group")).toHaveValue("");
    await expect(page.getByLabel("Order")).toHaveValue("desc");
    await page.waitForLoadState("load"); // Press Forward on a finished page.
    await page.goForward();
    await expect(page.locator("#group")).toHaveValue("operations");
    await expect(page.getByLabel("Sort by")).toHaveValue("screen");
  });
});

test("command palette labels what the plan locks", async ({ browser }, info) => {
  // Own session: a preview must not leak into tests that share the saved sign-in.
  const page = await (await browser.newContext({ ...info.project.use, storageState: undefined })).newPage();
  await signIn(page, "owner", "Harbour Supply Group");
  const find = async (text: string) => {
    await page.waitForLoadState("load"); // The shortcut needs the page script.
    await page.keyboard.press("ControlOrMeta+k");
    await expect(page.locator("#palette input")).toBeFocused();
    const swapped = page.evaluate(
      (q) => new Promise<void>((done) => document.addEventListener("htmx:afterSettle", (event) => {
        const { target, pathInfo } = (event as CustomEvent).detail;
        if (target.id === "palette-results" && pathInfo.finalRequestPath.endsWith(`q=${q}`)) done();
      })),
      text,
    );
    await page.locator("#palette input").fill(text);
    await swapped;
  };
  await find("agents");
  await expect(page.locator("#palette").getByRole("link", { name: "Agents", exact: true })).toBeVisible();
  await page.locator("#palette").getByRole("button", { name: "Close" }).click();

  await page.locator(".topbar .menu > summary").click();
  await page.getByLabel("Plan to preview").selectOption("evolve");
  await page.getByRole("button", { name: "Preview", exact: true }).click();
  await expect(page.getByText("Previewing as")).toBeVisible();
  await find("agents");
  const locked = page.locator("#palette").getByRole("button", { name: /Agents.*Locked/ }).first();
  await expect(locked).toBeVisible();
  await locked.focus();
  await page.keyboard.press("Enter");
  await expect(drawer(page)).toContainText("Available from");
  await page.keyboard.press("Escape");
  await find("approvals");
  await expect(page.locator('#palette a[href="/approvals/"]')).toHaveCount(0);
});
