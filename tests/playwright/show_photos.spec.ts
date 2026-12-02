import { expect, test } from "@playwright/test";

// Selector contract: devel/show_photos.py:117 and :135 define the gallery and lead figure.
// Failure means the load-only rotation lost variety, a photo identity, or the reviewed lead.
test("show galleries vary on reload without changing their photos or lead", async ({
  browser,
  page,
}) => {
  const showPath = "/shows/2026-01-morton_arboretum/";
  const fallback = await browser.newContext({ javaScriptEnabled: false });
  const fallbackPage = await fallback.newPage();
  await fallbackPage.goto(showPath);
  const photoLinks = (view: typeof page): Promise<string[]> =>
    view
      .locator(".show-photo-grid figure a")
      .evaluateAll((links) => links.map((link) => (link as HTMLAnchorElement).href));
  const originalGallery = await photoLinks(fallbackPage);
  const originalLead = await fallbackPage.locator(".show-photo--lead img").getAttribute("src");
  expect(originalGallery.length).toBeGreaterThan(1);
  await fallback.close();

  // Randomness is controlled only here, never by a product option or persisted visitor state.
  await page.addInitScript(() => {
    Math.random = (): number => (location.hash === "#photo-reload" ? 0.5 : 0);
  });
  await page.goto(showPath);
  expect(await photoLinks(page)).toEqual(originalGallery);

  // Changing an anchor and scrolling must not reshuffle an already loaded view.
  await page.evaluate(() => {
    location.hash = "photo-reload";
  });
  await page.getByRole("heading", { name: "Show photos", exact: true }).scrollIntoViewIfNeeded();
  expect(await photoLinks(page)).toEqual(originalGallery);

  await page.reload();
  const rotated = await photoLinks(page);
  expect(rotated).not.toEqual(originalGallery);
  const byHref = (left: string, right: string): number => left.localeCompare(right);
  expect([...rotated].sort(byHref)).toEqual([...originalGallery].sort(byHref));
  expect(await page.locator(".show-photo--lead img").getAttribute("src")).toBe(originalLead);
});
