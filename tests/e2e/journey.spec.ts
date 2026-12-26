import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { state, watch } from "./helpers";

test.describe.configure({ mode: "serial" });

async function delegate(page: Page, accent: string) {
  await page.goto("/");
  await page.getByRole("button", { name: "Delegate: Refresh our brand colour" }).click();
  const drawer = page.locator("#drawer");
  await drawer.getByLabel("Brand colour").fill(accent);
  await drawer.getByRole("button", { name: "See the plan" }).click();
  await expect(drawer.getByText("Waits for approval")).toBeVisible();
  const { violations } = await new AxeBuilder({ page }).include("#drawer").analyze();
  expect(violations.map((v) => v.id)).toEqual([]);
  await drawer.getByRole("button", { name: "Start" }).click();
  await expect(page).toHaveURL(/agents\/runs\//);
  // A real Celery worker advances the run while the page polls.
  await expect(page.locator("#h-steps + span")).toContainText("Awaiting approval", { timeout: 15_000 });
}

const accent = (page: Page) =>
  page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue("--accent").trim());

test("manager delegates, owner approves, theme goes live, then is rolled back", async ({ browser }) => {
  const manager = await (await browser.newContext({ storageState: state("manager") })).newPage();
  const owner = await (await browser.newContext({ storageState: state("owner") })).newPage();
  const clean = [watch(manager), watch(owner)];
  await owner.goto("/");
  const before = await accent(owner);

  await delegate(manager, "#FFE070");
  await expect(manager.getByText("An owner or administrator needs to approve this.")).toBeVisible();
  await expect(manager.getByRole("button", { name: "Approve" })).toHaveCount(0);

  await owner.goto("/approvals/");
  await owner.getByRole("link", { name: /Review/ }).last().click();
  expect(await accent(owner)).toBe(before);
  const after = await owner.locator(".diff tbody tr").first().locator("td").nth(2).innerText();
  const { violations } = await new AxeBuilder({ page: owner }).analyze();
  expect(violations.map((v) => v.id)).toEqual([]);
  await owner.getByLabel("Note (optional)").fill("Looks right");
  await owner.getByRole("button", { name: "Approve" }).click();
  await expect(owner.locator("#h-steps + span")).toContainText("Completed", { timeout: 15_000 });
  await expect(owner.getByText("Looks right").first()).toBeVisible();

  await manager.goto("/platform/design/");
  expect(await accent(manager)).toBe(after.trim());

  // Human-operated path on the same services: publish another version, then restore this one.
  await owner.goto("/platform/design/");
  await owner.locator("#accent").fill("#2F7D6B");
  await owner.locator("#accent").press("Tab");
  await expect(owner.locator("#contrast")).toContainText("This colour works");
  await owner.getByRole("button", { name: "Save draft" }).click();
  await owner.getByRole("button", { name: /^Publish v/ }).first().click();
  await expect.poll(() => accent(owner)).toBe("#2F7D6B");
  await owner.getByRole("button", { name: /^Restore v/ }).first().click();
  await expect.poll(() => accent(owner)).toBe(after.trim());
  clean.forEach((check) => check());
});

test("rejecting changes nothing live", async ({ browser }) => {
  const owner = await (await browser.newContext({ storageState: state("owner") })).newPage();
  await owner.goto("/");
  const before = await accent(owner);
  await delegate(owner, "#B3261E");
  await owner.getByRole("button", { name: "Reject" }).click();
  await expect(owner.locator("#h-steps + span")).toContainText("Partly completed");
  await owner.goto("/");
  expect(await accent(owner)).toBe(before);
});

test("assisted path suggests a colour and the person decides", async ({ browser }) => {
  const manager = await (await browser.newContext({ storageState: state("manager") })).newPage();
  await manager.goto("/platform/design/");
  await manager.locator("#accent").fill("#FFE070");
  await manager.locator("#accent").press("Tab");
  await manager.getByRole("link", { name: /^Use #/ }).click();
  await expect(manager.locator("#contrast")).toContainText("This colour works");
  await expect(manager.getByRole("button", { name: /^Publish/ })).toHaveCount(0);
});

test("member sees no agent or platform controls", async ({ browser }) => {
  const member = await (await browser.newContext({ storageState: state("member") })).newPage();
  await member.goto("/");
  await expect(member.getByRole("button", { name: "Delegate" })).toHaveCount(0);
  await expect(member.locator('[data-group="platform"]')).toHaveCount(0);
  const response = await member.goto("/platform/design/");
  expect(response?.status()).toBe(403);
});

test("plan preview locks features, explains them, then exits", async ({ browser }) => {
  const context = await browser.newContext({ storageState: undefined });
  const page = await context.newPage();
  await page.goto("/sign-in/");
  await page.getByLabel("Email").fill("owner@example.test");
  await page.getByLabel("Password").fill(process.env.E2E_PASSWORD ?? "");
  await page.getByRole("button", { name: "Sign in" }).click();
  // Atelier is on Evolve, which has no agents.
  await page.locator(".topbar .menu > summary").click();
  await page.getByLabel("Organization", { exact: true }).selectOption({ label: "Atelier Field Services" });
  await page.getByRole("button", { name: "Switch", exact: true }).click();
  await page.locator(".rail").getByRole("button", { name: /Agents/ }).first().click();
  await expect(page.locator("#drawer")).toContainText("Available from");
  await expect(page.locator("#drawer")).toContainText("Elite");
  await page.keyboard.press("Escape");
  expect((await page.goto("/agents/"))?.status()).toBe(403);

  await page.goto("/");
  await page.locator(".topbar .menu > summary").click();
  await page.getByLabel("Preview with less access").selectOption("viewer");
  await page.getByRole("button", { name: "Preview", exact: true }).click();
  await expect(page.getByText("Previewing as Viewer")).toBeVisible();
  await expect(page.locator('[data-group="platform"]')).toHaveCount(0);
  await page.getByRole("button", { name: "Exit preview" }).click();
  await expect(page.locator('.rail [data-group="platform"]')).toHaveCount(1);
});
