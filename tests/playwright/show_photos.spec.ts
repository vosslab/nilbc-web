import { expect, test } from "@playwright/test";

// Selector contract: devel/show_photos.py:113-116,143-145 renders the lead and gallery figures.
// Failure means the load-only rotation lost variety, a photo identity, or the reviewed lead.
test("show galleries vary on reload without changing their photos or lead", async ({
  browser,
  page,
}) => {
  const showPath = "/shows/2026-01-morton_arboretum/";
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.context().route("**/*", (route) => {
    const url = new URL(route.request().url());
    return url.hostname === "127.0.0.1" ? route.continue() : route.abort();
  });

  const fallback = await browser.newContext({ javaScriptEnabled: false });
  await fallback.route("**/*", (route) => {
    const url = new URL(route.request().url());
    return url.hostname === "127.0.0.1" ? route.continue() : route.abort();
  });
  const fallbackPage = await fallback.newPage();
  await fallbackPage.goto(showPath);
  const originalPhotos = await fallbackPage
    .locator("figure.show-photo")
    .evaluateAll((figures) => figures.map((figure) => figure.outerHTML));
  const originalGallery = await fallbackPage
    .locator(".show-photo-grid > figure.show-photo")
    .evaluateAll((figures) => figures.map((figure) => figure.outerHTML));
  const originalLead = await fallbackPage
    .locator(".show-photo--lead")
    .evaluate((lead) => lead.outerHTML);
  expect(originalGallery.length).toBeGreaterThan(1);
  await fallback.close();

  // Randomness is controlled only here, never by a product option or persisted visitor state.
  await page.addInitScript(() => {
    Math.random = (): number => (location.hash === "#photo-reload" ? 0.5 : 0);
  });
  await page.goto(showPath);
  const gallery = page.locator(".show-photo-grid > figure.show-photo");
  expect(await gallery.evaluateAll((figures) => figures.map((figure) => figure.outerHTML))).toEqual(
    originalGallery,
  );

  // Changing an anchor and scrolling must not reshuffle an already loaded view.
  await page.evaluate(() => {
    location.hash = "photo-reload";
  });
  await page.getByRole("heading", { name: "Show photos", exact: true }).scrollIntoViewIfNeeded();
  expect(await gallery.evaluateAll((figures) => figures.map((figure) => figure.outerHTML))).toEqual(
    originalGallery,
  );

  await page.reload();
  const rotated = await gallery.evaluateAll((figures) => figures.map((figure) => figure.outerHTML));
  expect(rotated).not.toEqual(originalGallery);
  expect([...rotated].sort()).toEqual([...originalGallery].sort());
  expect(
    await page
      .locator("figure.show-photo")
      .evaluateAll((figures) => figures.map((figure) => figure.outerHTML).sort()),
  ).toEqual([...originalPhotos].sort());
  expect(await page.locator(".show-photo--lead").evaluate((lead) => lead.outerHTML)).toBe(
    originalLead,
  );
  await expect(page.locator(".show-photo--lead img")).toHaveAttribute("fetchpriority", "high");
  await expect(page.locator('figure.show-photo img[fetchpriority="high"]')).toHaveCount(1);
  await expect(page.locator(".show-photo-grid img:not([loading='lazy'])")).toHaveCount(0);
  await expect(page.locator(".show-photo-grid img[fetchpriority]")).toHaveCount(0);
  expect(errors).toEqual([]);
});
