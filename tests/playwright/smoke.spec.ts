import { expect, test } from "@playwright/test";

const primaryLinks = [
  "Visit",
  "Builds",
  "Join the club",
  "Host a display",
  "Member resources",
  "Press & coverage",
];

const showLinks = ["Upcoming shows", "Past shows", "Library map", "Show photos", "What to expect"];

test("Home leads with the next show and keeps the desktop routes consistent", async ({
  browser,
}) => {
  for (const width of [1180, 1440]) {
    const desktopContext = await browser.newContext({ viewport: { width, height: 800 } });
    const desktop = await desktopContext.newPage();
    try {
      await desktop.goto("/");
      await desktop.evaluate(() => document.fonts.ready);

      const primary = desktop.getByRole("navigation", { name: "Primary navigation" });
      await expect(desktop.getByRole("link", { name: "NILBC Home" })).toBeVisible();
      await expect(primary.getByRole("link")).toHaveText(primaryLinks);
      await expect(desktop.locator(".md-sidebar--primary")).not.toBeVisible();
      for (const firstView of [
        desktop.getByRole("heading", { level: 1 }),
        desktop.getByRole("link", { name: "Find a show" }),
        desktop.locator(".next-show-card"),
      ]) {
        await expect(firstView).toBeInViewport({ ratio: 1 });
      }
      await expect(desktop.locator(".show-calendar")).toHaveCount(0);
    } finally {
      await desktopContext.close();
    }
  }

  const phoneContext = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const phone = await phoneContext.newPage();
  try {
    await phone.goto("/");
    await phone.evaluate(() => document.fonts.ready);
    await expect(phone.getByRole("link", { name: "Find a show" })).toBeInViewport();
    await expect(phone.locator(".next-show-card")).toBeInViewport({ ratio: 1 });
  } finally {
    await phoneContext.close();
  }
});

test("visitors can find a show, its history, and booking details", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "Many interests. One club." })).toBeFocused();
  await expect(page.getByRole("dialog", { name: "Site search" })).toHaveCount(1);
  await expect(
    page.getByRole("navigation", { name: "Primary navigation" }).getByRole("link", {
      name: "Host a display",
    }),
  ).toBeVisible();

  const nextShow = await page
    .locator(".next-show-card h2 a")
    .evaluateAll((links) => links[0]?.getAttribute("href"));
  const nextShowUrl = nextShow ? new URL(nextShow, page.url()).href : null;
  await page.getByRole("link", { name: "Find a show" }).click();
  await expect(page.getByRole("heading", { name: "Visit", level: 1 })).toBeVisible();
  const showNavigation = page.getByRole("navigation", { name: "Show navigation" });
  await expect(showNavigation.getByRole("link")).toHaveText(showLinks);
  await expect(
    page
      .getByRole("navigation", { name: "Primary navigation" })
      .getByRole("link", { name: "Visit" }),
  ).toHaveAttribute("aria-current", "page");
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
  await expect(
    page.getByRole("navigation", { name: "Show navigation" }).getByRole("link", {
      name: "Past shows",
    }),
  ).toHaveAttribute("aria-current", "page");
  await expect(
    page
      .getByRole("navigation", { name: "Primary navigation" })
      .getByRole("link", { name: "Visit" }),
  ).toHaveAttribute("aria-current", "location");
  const breadcrumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
  await expect(breadcrumbs.getByRole("link")).toHaveText(["Home", "Visit", "All shows"]);
  await expect(breadcrumbs.getByRole("link", { name: "All shows" })).toHaveAttribute(
    "aria-current",
    "page",
  );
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
  const showBreadcrumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
  await expect(showBreadcrumbs.getByRole("link").first()).toHaveText("Home");
  await expect(showBreadcrumbs.getByRole("link").nth(1)).toHaveText("Visit");
  await expect(showBreadcrumbs.getByRole("link").nth(2)).toHaveText("All shows");
  await expect(showBreadcrumbs.getByRole("link").last()).toHaveAttribute("aria-current", "page");
  await expect(page.getByRole("navigation", { name: "Show navigation" })).toBeVisible();
  await expect(
    page
      .getByRole("navigation", { name: "Primary navigation" })
      .getByRole("link", { name: "Visit" }),
  ).toHaveAttribute("aria-current", "location");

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
  await page.keyboard.press("/");
  await expect(search).toBeFocused();
  await expect(trigger).toHaveAttribute("aria-expanded", "true");
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
});

test("the compact drawer gives keyboard users access to the navigation sections", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");

  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "NILBC Home", exact: true })).toBeFocused();
  await page.keyboard.press("Tab");
  const trigger = page.getByRole("button", { name: "Open navigation" });
  await expect(trigger).toBeFocused();
  await page.keyboard.press("Enter");

  const drawer = page.getByRole("dialog", { name: "Site navigation" });
  await expect(drawer.getByRole("button", { name: "Close navigation" })).toBeFocused();
  const visitPages = drawer.getByRole("button", { name: "Visit pages", exact: true });
  await visitPages.focus();
  await page.keyboard.press("Enter");
  await expect(visitPages).toHaveAttribute("aria-expanded", "true");
  for (const name of ["Home", ...primaryLinks]) {
    await expect(drawer.getByRole("link", { name, exact: true })).toBeVisible();
  }
  await page.keyboard.press("Tab");
  await expect(drawer.getByRole("link", { name: "All shows" })).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await expect(drawer).toHaveCount(0);

  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog", { name: "Site navigation" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();

  await page.goto("/book-us/");
  const bookingTrigger = page.getByRole("button", { name: "Open navigation" });
  await bookingTrigger.click();
  await expect(
    page
      .getByRole("dialog", { name: "Site navigation" })
      .getByRole("link", { name: "Host a display", exact: true }),
  ).toBeVisible();
});

test("the Material path, footer, and menu routes remain available", async ({ page }) => {
  await page.goto("/builds/builder-spotlights/");

  const breadcrumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
  await expect(breadcrumbs.getByRole("link")).toHaveText([
    "Home",
    "Builds",
    "Builder of the Month",
  ]);
  await expect(breadcrumbs.getByRole("link", { name: "Builder of the Month" })).toHaveAttribute(
    "aria-current",
    "page",
  );

  const footer = page.locator(".md-footer");
  await expect(footer.getByRole("link", { name: "Instagram" })).toHaveAttribute(
    "href",
    "https://www.instagram.com/niltc/",
  );
  await expect(footer.getByRole("link", { name: "Facebook" })).toHaveAttribute(
    "href",
    "https://www.facebook.com/NILTC",
  );

  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Open navigation" }).click();
  const drawer = page.getByRole("dialog", { name: "Site navigation" });
  const buildsPages = drawer.getByRole("button", { name: "Builds pages", exact: true });
  await expect(buildsPages).toHaveAttribute("aria-expanded", "true");
  await buildsPages.click();
  await expect(buildsPages).toHaveAttribute("aria-expanded", "false");
  await buildsPages.click();
  await expect(buildsPages).toHaveAttribute("aria-expanded", "true");
  await expect(drawer.getByRole("link", { name: "Builder of the Month" })).toBeVisible();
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
