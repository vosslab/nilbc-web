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

test("show photo viewer browses the displayed show photos and restores its opener", async ({
  page,
}) => {
  const showPath = "/shows/2026-01-morton_arboretum/";
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(showPath);

  const photoLinks = page.locator("main .show-record figure.show-photo > a[href]:not(.show-video)");
  const photoUrls = await photoLinks.evaluateAll((links) =>
    links.map((link) => (link as HTMLAnchorElement).href),
  );
  expect(photoUrls.length).toBeGreaterThan(2);
  if (photoUrls.length < 3) {
    throw new Error("Morton Arboretum needs at least three photos for viewer navigation coverage");
  }
  const firstPhotoUrl = photoUrls[0];
  const openerIndex = 1;
  const openerPhotoUrl = photoUrls[openerIndex];
  const nextPhotoUrl = photoUrls[openerIndex + 1];
  const lastPhotoUrl = photoUrls[photoUrls.length - 1];
  if (!firstPhotoUrl || !openerPhotoUrl || !nextPhotoUrl || !lastPhotoUrl) {
    throw new Error("Show photo URLs must be present");
  }

  const opener = photoLinks.nth(openerIndex);
  await opener.click();

  const viewer = page.locator("#show-photo-viewer");
  const viewerImage = viewer.locator("[data-photo-viewer-stage] img");
  const displayedSource = (): Promise<string> =>
    viewerImage.evaluate((image) => (image as HTMLImageElement).src);
  const displayedPosition = (): Promise<string> =>
    viewer.locator("[data-photo-viewer-position]").innerText();
  const download = viewer.getByRole("link", { name: "Download photo" });

  await expect(viewer).toBeVisible();
  await expect(viewer).toHaveAttribute("aria-label", "Show photo viewer");
  expect(page.url()).toContain(showPath);
  expect(await displayedSource()).toBe(openerPhotoUrl);
  expect(await displayedPosition()).toBe(`${openerIndex + 1} of ${photoUrls.length}`);

  await viewer.getByRole("button", { name: "Next photo" }).click();
  expect(await displayedSource()).toBe(nextPhotoUrl);
  await expect(download).toHaveAttribute("href", nextPhotoUrl);
  await expect(download).toHaveAttribute("download", "");

  await page.keyboard.press("Escape");
  await expect(viewer).toBeHidden();
  await expect(opener).toBeFocused();

  const firstOpener = photoLinks.first();
  await firstOpener.click();
  await viewer.getByRole("button", { name: "Previous photo" }).click();
  expect(await displayedSource()).toBe(lastPhotoUrl);
  await page.keyboard.press("ArrowRight");
  expect(await displayedSource()).toBe(firstPhotoUrl);

  await page.keyboard.press("Escape");
  await expect(viewer).toBeHidden();
  await expect(firstOpener).toBeFocused();
});
