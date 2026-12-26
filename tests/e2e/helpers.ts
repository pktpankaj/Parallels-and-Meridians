import { expect, type Page } from "@playwright/test";

export const state = (who: string) => `test-results/.auth/${who}.json`;

/** Fails the test on any console error, page error, CSP violation or failed request. */
export function watch(page: Page) {
  const problems: string[] = [];
  page.on("console", (m) => m.type() === "error" && problems.push(m.text()));
  page.on("pageerror", (e) => problems.push(e.message));
  page.on("response", (r) => r.status() >= 500 && problems.push(`${r.status()} ${r.url()}`));
  return () => expect(problems).toEqual([]);
}

export async function noSidewaysScroll(page: Page) {
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow, `${page.url()} scrolls sideways`).toBeLessThanOrEqual(0);
}

/** A separate session, for tests that change session state such as organization or preview. */
export async function signIn(page: Page, who: string, organization?: string) {
  await page.goto("/sign-in/");
  await page.getByLabel("Email").fill(`${who}@example.test`);
  await page.getByLabel("Password").fill(process.env.E2E_PASSWORD ?? "");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Hello");
  if (organization) await switchTo(page, organization);
}

export async function switchTo(page: Page, organization: string) {
  await page.locator(".topbar .menu > summary").click();
  await page.getByLabel("Organization", { exact: true }).selectOption({ label: organization });
  await page.getByRole("button", { name: "Switch", exact: true }).click();
  await expect(page.locator("main")).toContainText(organization);
}
