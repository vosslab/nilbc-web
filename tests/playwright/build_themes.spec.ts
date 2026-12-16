import { expect, test } from "@playwright/test";

test.use({ javaScriptEnabled: false });

// The named ribbon and the current page state come from overrides/partials/section_ribbon.html.
test("the ribbon stays available across Builds and marks the current theme", async ({ page }) => {
  const ribbon = page.getByRole("navigation", { name: "Explore build themes" });
  await page.goto("/builds/");
  const themeLinks = await ribbon.getByRole("link").evaluateAll((links) =>
    links.map((link) => ({
      label: link.textContent?.trim(),
      url: (link as HTMLAnchorElement).href,
    })),
  );
  expect(themeLinks.map(({ label }) => label)).toEqual([
    "Trains",
    "Stations & rail yards",
    "Bridges & tunnels",
    "Factories & industry",
    "Cities & skyscrapers",
    "Landscapes & gardens",
    "Farms & countryside",
    "Castles",
    "Creatures & characters",
    "Minifigure stories",
    "Inside the models",
    "Lights and glow",
    "Space",
    "Planes",
    "Boats & water",
    "Roads & vehicles",
    "Holiday",
    "Halloween",
    "Pop culture",
    "Star Wars",
    "Harry Potter",
    "Disney & Pixar",
  ]);
  const themeUrls = themeLinks.map(({ url }) => url);
  const overviewThemeUrls = await page
    .locator(".builds-overview")
    .getByRole("heading", { level: 3 })
    .getByRole("link")
    .evaluateAll((links) => links.map((link) => (link as HTMLAnchorElement).href));
  const compareUrls = (left: string, right: string): number => left.localeCompare(right);
  expect([...overviewThemeUrls].sort(compareUrls)).toEqual([...themeUrls].sort(compareUrls));
  for (const url of themeUrls) {
    await page.goto(url);
    await expect(ribbon).toBeVisible();
    const currentTheme = ribbon.locator('[aria-current="page"]');
    await expect(currentTheme).toBeVisible();
    const otherThemes = await ribbon
      .getByRole("link")
      .evaluateAll((links) => links.map((link) => (link as HTMLAnchorElement).href));
    expect(otherThemes).toEqual(themeUrls.filter((themeUrl) => themeUrl !== url));
  }

  await page.goto("/builds/builder-profiles/");
  await expect(ribbon.getByRole("link")).toHaveCount(themeUrls.length);
  await page.goto("/builds/brick-table/");
  await expect(ribbon.getByRole("link")).toHaveCount(themeUrls.length);
  const table = page.getByRole("form", { name: "Brick table" });
  const tableEnd = await table.evaluate((form) => form.getBoundingClientRect().bottom);
  const ribbonStart = await ribbon.evaluate((nav) => nav.getBoundingClientRect().top);
  expect(ribbonStart).toBeGreaterThan(tableEnd);
});

test("a visitor can follow a different theme from the same show by keyboard", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/builds/");
  const citiesHeading = page
    .locator(".builds-overview")
    .getByRole("heading", { level: 3, name: "Cities and skyscrapers", exact: true })
    .getByRole("link", { name: "Cities and skyscrapers", exact: true });
  await citiesHeading.focus();
  await expect(citiesHeading).toBeFocused();
  await citiesHeading.press("Enter");
  await expect(page).toHaveURL(/\/builds\/cities\/$/);
  const photo = page
    .locator(".build-photo-gallery figure")
    .filter({ has: page.getByRole("img", { name: /A dark red brick-built Japanese bookshop/ }) });
  await expect(
    photo.getByRole("link", { name: /A dark red brick-built Japanese bookshop/ }),
  ).toHaveAttribute("href", /northbrook_street_2026\.webp$/);
  await photo.getByRole("link", { name: /Northbrook Public Library, October 2026/ }).press("Enter");
  await expect(page).toHaveURL(/\/shows\/2026-10-northbrook\/$/);
  await page.getByRole("link", { name: "Halloween builds", exact: true }).press("Enter");
  await expect(page).toHaveURL(/\/builds\/halloween\/$/);
  const firstShowLink = page.locator('.build-photo-gallery figcaption a[href*="/shows/"]').first();
  const destinationUrl = await firstShowLink.evaluate((link) => (link as HTMLAnchorElement).href);
  expect(destinationUrl).not.toContain("/shows/2026-10-northbrook/");
  await firstShowLink.press("Enter");
  await expect(page).toHaveURL(destinationUrl);
});

test("the build gallery opens the photo viewer and keeps the show link in its caption", async ({
  browser,
}) => {
  const context = await browser.newContext({ javaScriptEnabled: true });
  try {
    const page = await context.newPage();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/builds/cities/");
    const opener = page.getByRole("link", { name: /A dark red brick-built Japanese bookshop/ });
    await opener.press("Enter");
    const viewer = page.getByRole("dialog", { name: "Photo viewer" });
    await expect(viewer).toBeVisible();
    await expect(viewer.getByRole("img")).toHaveAttribute("src", /northbrook_street_2026\.webp$/);
    const showLink = viewer.getByRole("link", { name: /Northbrook Public Library, October 2026/ });
    await expect(showLink).toHaveAttribute("href", /\/shows\/2026-10-northbrook\/$/);
    await expect(viewer.getByRole("link", { name: "Download photo" })).toHaveAttribute(
      "href",
      /northbrook_street_2026\.webp$/,
    );
    await viewer.getByRole("button", { name: "Close photo viewer" }).press("Escape");
    await expect(opener).toBeFocused();
    await opener.press("Enter");
    await showLink.press("Enter");
    await expect(page).toHaveURL(/\/shows\/2026-10-northbrook\/$/);
  } finally {
    await context.close();
  }
});

test("the build-theme ribbon keeps public photo trails keyboard reachable", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  try {
    const page = await context.newPage();
    await page.goto("/builds/");

    const ribbon = page.getByRole("navigation", { name: "Explore build themes" });
    const trains = ribbon.getByRole("link", { name: "Trains", exact: true });
    const castles = ribbon.getByRole("link", { name: "Castles", exact: true });
    await expect(ribbon).toBeVisible();

    await trains.focus();
    await expect(trains).toBeFocused();
    await page.keyboard.press("Enter");
    await page.waitForURL(/\/builds\/trains\/$/);
    await expect(page.getByRole("heading", { name: "Trains", level: 1 })).toBeVisible();

    await page.goto("/builds/");
    await castles.focus();
    await expect(castles).toBeFocused();
    await page.keyboard.press("Enter");
    await page.waitForURL(/\/builds\/castles\/$/);
    await expect(page.getByRole("heading", { name: "Castles", level: 1 })).toBeVisible();

    await page.getByRole("link", { name: "Castle Collab", exact: true }).click();
    await expect(
      page.getByRole("heading", { name: "Collaborative castle display", level: 1 }),
    ).toBeVisible();
  } finally {
    await context.close();
  }
});
