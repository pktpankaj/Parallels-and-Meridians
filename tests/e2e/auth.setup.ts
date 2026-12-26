import { expect, test } from "@playwright/test";
import { state } from "./helpers";

for (const who of ["owner", "manager", "member"]) {
  test(`sign in as ${who}`, async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveURL(/sign-in/);
    await page.getByLabel("Email").fill(`${who}@example.test`);
    await page.getByLabel("Password").fill(process.env.E2E_PASSWORD ?? "");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Hello");
    // The owner belongs to two organizations. Start in the one with agents.
    if (who === "owner") {
      await page.locator(".topbar .menu > summary").click();
      await page.getByLabel("Organization", { exact: true }).selectOption({ label: "Harbour Supply Group" });
      await page.getByRole("button", { name: "Switch", exact: true }).click();
    }
    await page.context().storageState({ path: state(who) });
  });
}
