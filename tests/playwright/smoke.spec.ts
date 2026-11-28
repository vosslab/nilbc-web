import { expect, test } from "@playwright/test";

const audienceLinks = [
  "Visit",
  "Join the club",
  "Host a display",
  "Member resources",
  "Press & coverage",
];

test("Home gives all five audiences a visible route and leads with the next show", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");

  const audience = page.getByRole("navigation", { name: "Audience navigation" });
  await expect(audience.getByRole("link")).toHaveText(audienceLinks);
  for (const firstView of [
    audience,
    page.getByRole("heading", { level: 1 }),
    page.getByRole("link", { name: "Find a show" }),
    page.locator(".home-next-show"),
  ]) {
    await expect(firstView).toBeInViewport({ ratio: 1 });
  }
  await expect(page.locator(".show-calendar")).toHaveCount(0);

  await page.setViewportSize({ width: 390, height: 844 });
  await expect(audience).toBeInViewport({ ratio: 1 });
  await expect(page.getByRole("link", { name: "Find a show" })).toBeInViewport();
  await expect(page.locator(".home-next-show")).toBeInViewport({ ratio: 1 });
});

test("visitors can find a show, its history, and booking details", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "Many interests. One club." })).toBeFocused();
  await expect(page.getByRole("dialog", { name: "Site search" })).toHaveCount(1);
  const audience = page.getByRole("navigation", { name: "Audience navigation" });
  await expect(audience.getByRole("link", { name: "Host a display" })).toBeVisible();

  const nextShow = await page
    .locator(".next-show-card h2 a")
    .evaluateAll((links) => links[0]?.getAttribute("href"));
  const nextShowUrl = nextShow ? new URL(nextShow, page.url()).href : null;
  await page.getByRole("link", { name: "Find a show" }).click();
  await expect(page.getByRole("heading", { name: "Visit", level: 1 })).toBeVisible();
  if (nextShowUrl) {
    await expect(page.locator(".show-calendar")).toBeVisible();
    await page.locator(".show-list .show-card h3 a").first().click();
    await expect(page).toHaveURL(nextShowUrl);
    await page.getByRole("link", { name: "What to expect at a show" }).click();
    await expect(page.getByRole("heading", { name: "Visiting a show", level: 1 })).toBeVisible();
  } else {
    await expect(page.getByText("New confirmed public dates will appear here.")).toBeVisible();
  }

  await page.goto("/shows/archive/");
  const archive = page.getByRole("table", { name: /Every documented past club show/ });
  await expect(archive).toBeVisible();
  expect(await archive.locator("tbody tr").count()).toBeGreaterThan(1);

  const venueButton = archive.getByRole("button", { name: "Venue", exact: true });
  await venueButton.focus();
  await page.keyboard.press("Enter");
  await expect(venueButton.locator("xpath=ancestor::th")).toHaveAttribute("aria-sort", "ascending");
  await expect(page.getByRole("status")).toContainText("Sorted by Venue, ascending");

  const firstShow = archive.locator("tbody th a").first();
  await firstShow.click();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/book-us/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: /Email the club/ })).toHaveAttribute(
    "href",
    /mailto:/,
  );
});

test("the show archive remains useful without its sorting enhancement", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  await page.goto("/shows/archive/");
  await expect(page.getByRole("table", { name: /Every documented past club show/ })).toBeVisible();
  await expect(page.getByRole("button", { name: "Venue", exact: true })).toHaveCount(0);
  await expect(page.locator("tbody th a").first()).toHaveAttribute("href", /\.\.\/.+\//);
  await context.close();
});

test("the compact header opens and closes site search from the keyboard", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");

  await page.getByRole("link", { name: "Skip to content" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { level: 1 })).toBeFocused();

  const trigger = page.getByRole("button", { name: "Open site search" });
  await trigger.focus();
  await page.keyboard.press("Enter");
  const search = page.getByRole("textbox", { name: "Search", exact: true });
  await expect(search).toBeFocused();
  await expect(page.getByText("Type to start searching")).toBeVisible();
  await search.pressSequentially("Library");
  await expect(page.locator(".md-search-result__list li a").first()).toBeVisible();

  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await expect(trigger).toHaveAttribute("aria-expanded", "false");
  await page.keyboard.press("Tab");
  const visit = page
    .getByRole("navigation", { name: "Audience navigation" })
    .getByRole("link", { name: "Visit" });
  await expect(visit).toBeFocused();
  await page.keyboard.press("/");
  await expect(search).toBeFocused();
  await expect(trigger).toHaveAttribute("aria-expanded", "true");
  await page.keyboard.press("Escape");
  await expect(visit).toBeFocused();
});

test("the compact drawer gives keyboard users access to the navigation sections", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");

  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
  await page.keyboard.press("Tab");
  const trigger = page.getByRole("button", { name: "Open navigation" });
  await expect(trigger).toBeFocused();
  await page.keyboard.press("Enter");

  const drawer = page.getByRole("dialog", { name: "Site navigation" });
  await expect(drawer.getByRole("button", { name: "Close navigation" })).toBeFocused();
  const shows = drawer.getByRole("button", { name: "Shows", exact: true });
  for (const link of [
    drawer.getByRole("link", { name: "Northern Illinois Brick Club" }),
    drawer.getByRole("link", { name: "Home", exact: true }),
    ...audienceLinks.map((name) => drawer.getByRole("link", { name, exact: true })),
    shows,
  ]) {
    await page.keyboard.press("Tab");
    await expect(link).toBeFocused();
  }
  await page.keyboard.press("Enter");
  const back = drawer.getByRole("button", { name: "Shows, back to main navigation" });
  await expect(back).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(drawer.getByRole("link", { name: "All shows" })).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await expect(drawer).toHaveCount(0);

  await page.keyboard.press("Enter");
  await back.focus();
  await page.keyboard.press("Enter");
  await expect(shows).toBeFocused();
  await page.keyboard.press("Enter");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "All shows", level: 1 })).toBeVisible();

  await page.goto("/book-us/");
  await trigger.click();
  const bookingRows = drawer.getByText("Host a display", { exact: true }).filter({ visible: true });
  await expect(bookingRows).toHaveCount(1);
});

test("the archive sorts recorded figures before missing figures in either direction", async ({
  page,
}) => {
  await page.goto("/shows/archive/");
  const table = page.getByRole("table", { name: /Every documented past club show/ });
  const members = table.getByRole("button", { name: "Members exhibiting" });
  await expect(members).toBeVisible();

  await table.evaluate((element: HTMLTableElement) => {
    const body = element.tBodies[0]!;
    const sample = [...body.rows].slice(0, 3);
    body.replaceChildren(...sample);
    for (const [index, value] of ["10", "2", ""].entries()) {
      const cell = sample[index]!.cells[5]!;
      cell.dataset.sortValue = value;
      cell.textContent = value || "Unrecorded";
    }
  });

  const figures = table.locator("tbody tr > td:nth-child(6)");
  await members.click();
  await expect(figures).toHaveText(["2", "10", "Unrecorded"]);
  await members.click();
  await expect(figures).toHaveText(["10", "2", "Unrecorded"]);
});
