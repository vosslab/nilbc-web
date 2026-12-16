import { expect, test } from "@playwright/test";

const primaryLinks = [
  "Visit",
  "Builds",
  "Join the club",
  "For libraries & venues",
  "Member resources",
  "Press & coverage",
];

test("the header club name links home on desktop and mobile without JavaScript", async ({
  browser,
}) => {
  const context = await browser.newContext({ javaScriptEnabled: false, hasTouch: true });
  try {
    const page = await context.newPage();
    const title = page
      .getByRole("banner")
      .getByRole("link", { name: "Northern Illinois Brick Club (NILBC)", exact: true });

    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/shows/past-shows/");
    await title.click();
    await expect(page).toHaveURL("/");

    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/shows/past-shows/");
    await title.focus();
    await expect(title).toBeFocused();
    await title.tap();
    await expect(page).toHaveURL("/");
  } finally {
    await context.close();
  }
});

test("Home puts the next public show and visitor links in the first view", async ({ page }) => {
  await page.setViewportSize({ width: 1180, height: 738 });
  await page.goto("/");
  await page.evaluate(() => document.fonts.ready);

  const findShow = page.getByRole("link", { name: "Find a show", exact: true });
  const nextShow = page.getByRole("region", { name: "Next public show", exact: true });
  await expect(page.getByRole("heading", { level: 1 })).toBeInViewport({ ratio: 1 });
  await expect(findShow).toBeInViewport({ ratio: 1 });
  await expect(nextShow).toBeInViewport({ ratio: 1 });
  for (const name of [
    "Join the club",
    "Bring a LEGO exhibit to your library or event",
    "Member resources",
    "Press & coverage",
  ]) {
    await expect(page.locator("article").getByRole("link", { name, exact: true })).toBeInViewport();
  }

  await page.setViewportSize({ width: 390, height: 844 });
  await expect(findShow).toBeInViewport();
  await expect(nextShow).toBeInViewport({ ratio: 1 });
});

test("the home spotlight connects visitors to a past show and its photo without JavaScript", async ({
  browser,
}) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  try {
    const page = await context.newPage();
    const findShow = page.getByRole("link", { name: "Find a show", exact: true });
    const spotlight = page.locator(".home-spotlight");
    const featured = spotlight.getByRole("heading", { level: 2 }).getByRole("link");
    const photo = spotlight.getByRole("img");
    const archive = spotlight.getByRole("link", { name: "All past shows", exact: true });
    const builds = spotlight.getByRole("link", { name: "Explore builds", exact: true });

    for (const width of [1440, 390]) {
      await page.setViewportSize({ width, height: 844 });
      await page.goto("/");
      await page.evaluate(() => document.fonts.ready);
      await expect(findShow).toBeInViewport();
      await expect(featured).toBeVisible();
      await expect(archive).toBeVisible();
      await expect(builds).toBeVisible();
      const [findShowBox, spotlightBox] = await Promise.all([
        findShow.boundingBox(),
        spotlight.boundingBox(),
      ]);
      expect(spotlightBox!.y).toBeGreaterThanOrEqual(findShowBox!.y + findShowBox!.height);
      await photo.scrollIntoViewIfNeeded();
      await expect(photo).toHaveAccessibleName(/\S/);
      await expect
        .poll(() => photo.evaluate((image: HTMLImageElement) => image.naturalWidth))
        .toBeGreaterThan(0);
      const photoUrl = await photo.evaluate((image: HTMLImageElement) => image.currentSrc);
      expect(new URL(photoUrl).origin).toBe(new URL(page.url()).origin);
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
        width,
      );
    }

    const showTitle = await featured.innerText();
    const photoDescription = (await photo.getAttribute("alt"))!;
    await featured.click();
    await expect(
      page.getByRole("heading", { level: 1, name: showTitle, exact: true }),
    ).toBeVisible();
    const breadcrumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
    await expect(breadcrumbs.getByRole("link", { name: "Past shows", exact: true })).toBeVisible();
    await expect(
      page.locator("figure.show-photo").getByRole("img", { name: photoDescription, exact: true }),
    ).toBeVisible();

    await page.goBack();
    await archive.click();
    await expect(page.getByRole("heading", { level: 1, name: "Past shows" })).toBeVisible();
    await page.goBack();
    await builds.click();
    await expect(page.getByRole("heading", { level: 1, name: "Worlds we build" })).toBeVisible();
  } finally {
    await context.close();
  }
});

test("visitors can find a show, its history, and booking details", async ({ page }) => {
  await page.setViewportSize({ width: 1024, height: 800 });
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: "Many interests. One club." })).toBeFocused();
  await expect(page.getByRole("dialog", { name: "Site search" })).toHaveCount(1);
  await expect(
    page
      .locator("article")
      .getByRole("link", { name: "Bring a LEGO exhibit to your library or event", exact: true }),
  ).toBeVisible();

  const nextShow = await page
    .locator(".next-show-card h2 a")
    .evaluateAll((links) => links[0]?.getAttribute("href"));
  const nextShowUrl = nextShow ? new URL(nextShow, page.url()).href : null;
  if (!nextShowUrl) {
    await expect(page.locator(".next-show--empty")).toContainText(
      "Our next public show will be announced here.",
    );
  }
  await page.getByRole("link", { name: "Find a show", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Visit", level: 1 })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Show navigation" })).toHaveCount(0);
  await expect(page.getByRole("navigation", { name: "Breadcrumbs" }).getByRole("link")).toHaveText([
    "Home",
    "Visit",
  ]);
  const showRibbon = page.getByRole("navigation", { name: "Explore shows" });
  const ribbonItems = showRibbon.locator(".section-ribbon__item");
  await expect(ribbonItems).toHaveText([
    "Upcoming shows",
    "Find by ZIP code",
    "Visitor guide",
    "Past shows",
    "Show gallery",
    "Library map",
    "Library directory",
  ]);
  await expect(ribbonItems.locator('[aria-hidden="true"] svg')).toHaveCount(7);
  await page.evaluate(() => document.fonts.ready);
  const itemTops = await ribbonItems.evaluateAll((items) =>
    items.map((item) => item.getBoundingClientRect().top),
  );
  expect(Math.max(...itemTops) - Math.min(...itemTops)).toBeLessThan(1);
  for (const name of [/^past shows$/i, /^library map$/i, /^show gallery$/i]) {
    await expect(showRibbon.getByRole("link", { name, exact: true })).toBeVisible();
  }
  if (nextShowUrl) {
    const visitShowLinks = page.locator(".upcoming-shows .upcoming-show h3 a");
    const nextShowIndex = await visitShowLinks.evaluateAll(
      (links, expectedUrl) =>
        links.findIndex((link) => (link as HTMLAnchorElement).href === expectedUrl),
      nextShowUrl,
    );
    expect(nextShowIndex).toBeGreaterThanOrEqual(0);
    await visitShowLinks.nth(nextShowIndex).click();
    await expect(page).toHaveURL(nextShowUrl);
    await page
      .getByRole("navigation", { name: "Breadcrumbs" })
      .getByRole("link", { name: "Visit", exact: true })
      .click();
  }
  await showRibbon.getByRole("link", { name: "Visitor guide" }).click();
  await expect(page.getByRole("heading", { name: "Visiting a show", level: 1 })).toBeVisible();

  await page.goto("/shows/past-shows/");
  const breadcrumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
  await expect(breadcrumbs.getByRole("link")).toHaveText(["Home", "Visit", "Past shows"]);
  await expect(breadcrumbs.getByRole("link", { name: "Past shows" })).toHaveAttribute(
    "aria-current",
    "page",
  );
  const archive = page.getByRole("table", { name: /Past club shows/ });
  await expect(archive).toBeVisible();
  expect(await archive.locator("tbody tr").count()).toBeGreaterThan(1);

  const yearHeader = archive.getByRole("columnheader", { name: "Year", exact: true });
  await expect(yearHeader).toHaveAttribute("aria-sort", "descending");
  await yearHeader.getByRole("button").click();
  const years = (await archive.locator("tbody tr > :first-child").allTextContents()).map((year) =>
    Number(year.slice(0, 4)),
  );
  expect(years).toEqual([...years].sort((a, b) => a - b));

  const dateButton = archive.getByRole("button", { name: "Date", exact: true });
  await dateButton.click();
  const dates = await archive
    .locator("tbody time")
    .evaluateAll((times) => times.map((time) => time.getAttribute("datetime")));
  expect(dates).toEqual(
    [...dates].sort((left, right) => String(left).localeCompare(String(right))),
  );

  const villageButton = archive.getByRole("button", { name: "Village", exact: true });
  await villageButton.focus();
  await page.keyboard.press("Enter");
  await expect(villageButton.locator("xpath=ancestor::th")).toHaveAttribute(
    "aria-sort",
    "ascending",
  );
  await expect(page.getByRole("status")).toContainText("Sorted by Village, ascending");

  const firstShow = archive.locator("tbody th a").first();
  await firstShow.click();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const showBreadcrumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
  await expect(showBreadcrumbs.getByRole("link").first()).toHaveText("Home");
  await expect(showBreadcrumbs.getByRole("link").nth(1)).toHaveText("Visit");
  await expect(showBreadcrumbs.getByRole("link").nth(2)).toHaveText("Past shows");
  await expect(showBreadcrumbs.getByRole("link").last()).toHaveAttribute("aria-current", "page");
  await expect(page.getByRole("button", { name: "Open navigation" })).toBeVisible();

  await page.goto("/book-us/");
  await expect(
    page.getByRole("heading", { name: "Bring a LEGO exhibit to your library or event", level: 1 }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Ask about booking an exhibit", exact: true }),
  ).toHaveAttribute("href", "mailto:niltc.contact@gmail.com?subject=Exhibit%20invitation");
});

test("the show archive remains useful without its sorting enhancement", async ({ browser }) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  const page = await context.newPage();
  await page.goto("/shows/past-shows/");
  await expect(page.getByRole("table", { name: /Past club shows/ })).toBeVisible();
  await expect(page.getByRole("button", { name: "Village", exact: true })).toHaveCount(0);
  await expect(page.locator("#show-archive-scroll-hint")).toBeVisible();
  await expect(page.locator("tbody th a").first()).toHaveAttribute("href", /\.\.\/.+\//);
  await expect(page.getByRole("columnheader", { name: "Members with a display" })).toBeVisible();
  await context.close();
});

test("the fallback navigation stays keyboard reachable without JavaScript", async ({ browser }) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  const page = await context.newPage();
  await page.goto("/");
  await page.evaluate(() => window.scrollTo(0, 300));
  const scrollBeforeNavigation = await page.evaluate(() => window.scrollY);

  const trigger = page.getByRole("link", { name: "Open navigation" });
  await trigger.focus();
  await page.keyboard.press("Enter");
  const navigation = page.getByRole("navigation", { name: "Navigation" });
  await expect(navigation).toBeInViewport();
  const close = navigation.getByRole("link", { name: "Close navigation" });
  await expect(close).toBeVisible();
  const home = navigation.getByRole("link", { name: "Home", exact: true });
  await home.focus();
  await page.keyboard.press("Tab");
  await expect(navigation.getByRole("link", { name: "Visit", exact: true })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(
    navigation.getByRole("link", { name: "Find a show by ZIP code", exact: true }),
  ).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(navigation.getByRole("link", { name: "Past shows", exact: true })).toBeFocused();
  await page.keyboard.press("Tab");
  const libraryMap = navigation.getByRole("link", { name: "Library show map", exact: true });
  await expect(libraryMap).toBeFocused();
  await libraryMap.focus();
  await close.focus();
  await page.keyboard.press("Enter");
  await expect(navigation).not.toBeVisible();
  await expect(page.locator("#site-navigation-closed")).toBeFocused();
  await expect(page).toHaveURL(/#site-navigation-closed$/);
  expect(await page.evaluate(() => window.scrollY)).toBe(scrollBeforeNavigation);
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

test("the theme switch follows the device until a visitor overrides it", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.goto("/");

  const body = page.locator("body");
  const themeSwitch = page.getByRole("banner").getByRole("button", {
    name: /(?:light|dark) (?:mode|color scheme)/i,
  });
  await expect(body).toHaveAttribute("data-md-color-scheme", "slate");
  await themeSwitch.press("Enter");
  await expect(body).toHaveAttribute("data-md-color-scheme", "default");

  await page.emulateMedia({ colorScheme: "light" });
  await page.emulateMedia({ colorScheme: "dark" });
  await page.reload();
  await expect(body).toHaveAttribute("data-md-color-scheme", "default");
  await themeSwitch.press("Space");
  await expect(body).toHaveAttribute("data-md-color-scheme", "slate");

  await page.emulateMedia({ colorScheme: "light" });
  await expect(body).toHaveAttribute("data-md-color-scheme", "default");
});

test("the drawer gives keyboard users the same navigation at desktop and phone widths", async ({
  page,
}) => {
  const pageErrors: string[] = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));

  for (const width of [1180, 1440, 390]) {
    await page.setViewportSize({ width, height: 844 });
    await page.goto("/");

    await page.keyboard.press("Tab");
    await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
    await page.keyboard.press("Tab");
    await expect(
      page.getByRole("link", { name: "Northern Illinois Brick Club home", exact: true }),
    ).toBeFocused();
    await page.keyboard.press("Tab");
    const trigger = page.getByRole("button", { name: "Open navigation" });
    await expect(trigger).toBeFocused();
    await page.keyboard.press("Enter");

    const drawer = page.getByRole("dialog", { name: "Site navigation" });
    const close = drawer.getByRole("button", { name: "Close navigation" });
    await expect(close).toBeFocused();
    const drawerLayout = await drawer.evaluate((element) => {
      const title = element.querySelector(".md-nav--primary > .md-nav__title");
      const closeButton = element.querySelector(".site-drawer-close");
      const rowTargets = [
        ...element.querySelectorAll(
          ".md-nav--primary > .md-nav__list > .md-nav__item > a.md-nav__link, .md-nav--primary > .md-nav__list > .md-nav__item > .md-nav__container > :is(a.md-nav__link, .site-nav-section)",
        ),
      ];
      if (!title || !closeButton || !rowTargets.length) {
        throw new Error("Drawer structure changed");
      }
      const drawer = element.getBoundingClientRect();
      const titleBox = title.getBoundingClientRect();
      const closeBox = closeButton.getBoundingClientRect();
      return {
        titleTop: titleBox.top - drawer.top,
        titleBottom: titleBox.bottom - drawer.top,
        closeTop: closeBox.top - drawer.top,
        closeBottom: closeBox.bottom - drawer.top,
        rowHeights: rowTargets.map((row) => row.getBoundingClientRect().height),
      };
    });
    expect(drawerLayout.titleTop).toBeLessThan(2);
    expect(drawerLayout.closeTop).toBeGreaterThanOrEqual(drawerLayout.titleTop);
    expect(drawerLayout.closeBottom).toBeLessThanOrEqual(drawerLayout.titleBottom);
    expect(Math.min(...drawerLayout.rowHeights)).toBeGreaterThanOrEqual(44);
    expect(
      Math.max(...drawerLayout.rowHeights) - Math.min(...drawerLayout.rowHeights),
    ).toBeLessThan(1);
    for (const name of ["Home", ...primaryLinks, "About"]) {
      await expect(drawer.getByRole("link", { name, exact: true })).toBeVisible();
    }
    const visitPages = drawer.getByRole("button", { name: "Visit pages", exact: true });
    await visitPages.focus();
    await page.keyboard.press("Enter");
    await expect(visitPages).toHaveAttribute("aria-expanded", "true");
    await page.keyboard.press("Tab");
    await expect(
      drawer.getByRole("link", { name: "Find a show by ZIP code", exact: true }),
    ).toBeFocused();
    await page.keyboard.press("Tab");
    await expect(drawer.getByRole("link", { name: "Past shows" })).toBeFocused();
    await expect(drawer.getByRole("link", { name: "Library show map" })).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(trigger).toBeFocused();
    await expect(drawer).not.toBeVisible();

    await page.keyboard.press("Enter");
    await close.click();
    await expect(trigger).toBeFocused();
    await expect(trigger).toHaveAttribute("aria-expanded", "false");

    await trigger.click();
    await page.mouse.click(width - 8, 200);
    await expect(drawer).not.toBeVisible();
    await expect(trigger).toBeFocused();

    await trigger.click();
    await drawer.getByRole("link", { name: "For libraries & venues", exact: true }).click();
    await expect(page).toHaveURL(/\/book-us\/$/);
    await expect(
      page.getByRole("heading", {
        name: "Bring a LEGO exhibit to your library or event",
        level: 1,
      }),
    ).toBeVisible();
    expect(pageErrors).toEqual([]);
  }
});

test("Past shows sorts recorded figures before missing figures in either direction", async ({
  page,
}) => {
  await page.goto("/shows/past-shows/");
  const table = page.getByRole("table", { name: /Past club shows/ });
  const members = table.getByRole("button", { name: "Members with a display" });
  await expect(members).toBeVisible();
  const column = await members.evaluate((button) => button.closest("th")!.cellIndex);

  await table.evaluate((element: HTMLTableElement, index) => {
    const body = element.tBodies[0]!;
    const sample = [...body.rows].slice(0, 3);
    body.replaceChildren(...sample);
    for (const [row, value] of ["10", "2", ""].entries()) {
      const cell = sample[row]!.cells[index]!;
      cell.dataset.sortValue = value;
      cell.textContent = value || "Unrecorded";
    }
  }, column);

  const figures = table.locator(`tbody tr > td:nth-child(${column + 1})`);
  await members.click();
  await expect(figures).toHaveText(["2", "10", "Unrecorded"]);
  await members.click();
  await expect(figures).toHaveText(["10", "2", "Unrecorded"]);
});

test("Past shows scrolls inside the table without overflowing the page on a phone", async ({
  page,
}) => {
  await page.goto("/shows/past-shows/");
  const region = page.getByRole("region", { name: /Past club shows/ });
  await page.evaluate(() => document.fonts.ready);
  await page.setViewportSize({ width: 390, height: 800 });
  const layout = await region.evaluate((element) => ({
    tableScrolls: element.scrollWidth > element.clientWidth,
    pageScrolls: document.documentElement.scrollWidth > innerWidth,
  }));
  expect(layout.tableScrolls).toBe(true);
  expect(layout.pageScrolls).toBe(false);
  await expect(region).toHaveAttribute("aria-describedby", "show-archive-scroll-hint");
  await expect(page.locator("#show-archive-scroll-hint")).toBeVisible();
});

test("a builder profile opens its credited photo in the keyboard-accessible viewer", async ({
  page,
}) => {
  await page.goto("/builds/builder-profiles/");
  const profile = page.locator(".builder-profile").filter({
    has: page.getByRole("heading", { name: "Roger Snow", exact: true }),
  });
  const photo = profile.locator("a[data-photo-viewer-link]");
  const imageUrl = await photo.getAttribute("href");

  await photo.focus();
  await page.keyboard.press("Enter");
  const viewer = page.getByRole("dialog", { name: "Photo viewer", exact: true });
  await expect(viewer).toBeVisible();
  const download = viewer.getByRole("link", { name: "Download photo" });
  const currentPhoto = await download.evaluate((link: HTMLAnchorElement) => link.href);
  expect(currentPhoto).toBe(new URL(imageUrl!, page.url()).href);
  await expect(viewer.getByRole("link", { name: "Brickshelf (Kevin K.)" })).toBeVisible();

  await page.keyboard.press("Escape");
  await expect(viewer).toBeHidden();
  await expect(photo).toBeFocused();
});

test("an archived show opens a gallery photo from the keyboard without JavaScript", async ({
  browser,
}) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  try {
    const page = await context.newPage();
    await page.goto("/shows/2026-10-northbrook/");

    const lead = page.locator(".show-photo--lead img");
    await expect(lead).toBeVisible();
    await expect(lead).toHaveAttribute("alt", /\S/);
    await expect(page.getByRole("heading", { name: "Show photos", level: 2 })).toBeVisible();
    const photo = page.locator(".show-photo-grid a").first();
    await photo.focus();
    const imageUrl = await photo.evaluate((link: HTMLAnchorElement) => link.href);
    await page.keyboard.press("Enter");
    await expect(page).toHaveURL(imageUrl);
  } finally {
    await context.close();
  }
});
