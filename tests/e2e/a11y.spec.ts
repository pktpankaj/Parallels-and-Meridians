import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { noSidewaysScroll, state, watch } from "./helpers";

test.use({ storageState: state("owner") });

const pages = [
  "/", "/agents/", "/approvals/", "/activity/", "/platform/inventory/", "/platform/design/",
  "/platform/design/?accent=%23FFE070", "/platform/components/", "/platform/diagnostics/",
  "/platform/switches/", "/platform/breakpoints/", "/modules/M14/", "/modules/M36/",
];
for (const scheme of ["light", "dark"] as const) {
  for (const path of pages) {
    test(`${scheme} ${path}`, async ({ page }) => {
      const clean = path === "/modules/M36/" ? () => {} : watch(page); // 403 by design
      await page.emulateMedia({ colorScheme: scheme, reducedMotion: "reduce" });
      await page.goto(path);
      const scan = new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]);
      const { violations } = await scan.exclude("iframe").analyze();
      const found = violations.flatMap((v) => v.nodes.map((n) => `${v.id}: ${n.target} ${n.any[0]?.message ?? ""}`));
      expect(found).toEqual([]);
      await noSidewaysScroll(page);
      clean();
    });
  }
}

test("sign-in page", async ({ browser }) => {
  const page = await (await browser.newContext({ storageState: undefined })).newPage();
  await page.goto("/sign-in/");
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map((v) => v.id)).toEqual([]);
  await noSidewaysScroll(page);
});

for (const language of ["fr", "de", "es", "it"]) {
  test(`${language} text fits`, async ({ page, context, baseURL }) => {
    await context.addCookies([{ name: "django_language", value: language, url: baseURL! }]);
    for (const path of ["/", "/platform/design/", "/agents/", "/platform/switches/"]) {
      await page.goto(path);
      await expect(page.locator("html")).toHaveAttribute("lang", language);
      await noSidewaysScroll(page);
    }
  });
}
