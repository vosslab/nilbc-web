import { expect, test, type Page } from "@playwright/test";

// Selector contract: site_src/assets/nearby_shows.js and site_hooks/library_map.py.
// The ZIP fixture stays inline so its location and expected distance are part of this behavior test.
const ZIP_FIXTURE = `zip,lat,lon
11111,41.0000,-88.0000
`;

async function loadNearbyFixture(page: Page): Promise<void> {
  const fixture = `
    <script defer src="/assets/nearby_shows.js"></script>
    <search data-nearby-shows hidden>
      <form data-nearby-shows-form data-zip-index="/fixtures/zip-centroids.csv">
        <label for="nearby-zip">U.S. ZIP code</label>
        <input id="nearby-zip" name="zip" pattern="[0-9]{5}" required>
        <button type="submit">Find nearby shows</button>
        <button type="button" data-nearby-shows-clear hidden>Show all upcoming shows</button>
        <p data-nearby-shows-status role="status"></p>
      </form>
      <ol data-nearby-shows-results hidden aria-label="Nearby shows"></ol>
    </search>
    <div class="show-list">
      <section class="visit-month">
        <article class="show-card" data-show-id="arlington-heights" data-zip-eligible data-show-lat="41.1000"
          data-show-lon="-88.0000">
          <h4><a href="/shows/2027-02-arlington-heights/">Arlington Heights Memorial Library</a></h4>
          <p><time class="show-card__when" datetime="2027-02-06">February 6-7, 2027</time> *
            <span class="show-card__location">Arlington Heights, IL</span></p>
        </article>
        <article class="show-card" data-show-id="schaumburg" data-zip-eligible data-show-lat="41.0500"
          data-show-lon="-88.0000">
          <h4><a href="/shows/2027-01-schaumburg/">Schaumburg Public Library</a></h4>
          <p><time class="show-card__when" datetime="2027-01-30">January 30-31, 2027</time> *
            <span class="show-card__location">Schaumburg, IL</span></p>
        </article>
        <article class="show-card" data-show-id="far" data-zip-eligible data-show-lat="41.2000"
          data-show-lon="-88.0000">
          <h4><a href="/shows/2027-01-far/">Far show</a></h4>
          <p><time class="show-card__when" datetime="2027-01-30">January 30, 2027</time> *
            <span class="show-card__location">Faraway, IL</span></p>
        </article>
        <article class="show-card" data-show-id="member" data-zip-eligible data-show-lat="41.0750"
          data-show-lon="-88.0000">
          <h4><a href="/shows/member-show/">Member show</a></h4>
          <p><time class="show-card__when" datetime="2027-01-31">January 31, 2027</time> *
            <span class="show-card__location">Members Garden, IL</span></p>
          <p class="show-card__access"><strong>Open only to host members with timed tickets.</strong></p>
        </article>
        <time class="show-calendar__day--show" datetime="2027-01-30">30
          <span data-calendar-show="far">Far show</span>
        </time>
        <time class="show-calendar__day--show" datetime="2027-01-31">31
          <span data-calendar-show="schaumburg">Schaumburg Public Library</span>
          <span data-calendar-show="arlington-heights">Arlington Heights Memorial Library</span>
          <span data-calendar-show="member">Member show</span>
        </time>
      </section>
      <section class="visit-month">
        <article class="show-card" data-show-id="schaumburg" data-zip-eligible data-show-lat="41.0500"
          data-show-lon="-88.0000">
          <h4><a href="/shows/2027-01-schaumburg/">Schaumburg Public Library</a></h4>
          <p><time class="show-card__when" datetime="2027-02-01">February 1, 2027</time> *
            <span class="show-card__location">Schaumburg, IL</span></p>
        </article>
      </section>
      <section class="visit-month">
        <article class="show-card" data-show-id="unmapped" data-zip-eligible><h4><a href="/shows/unmapped-show/">Unmapped show</a></h4></article>
        <article class="show-card" data-show-id="month-only"><h4><a href="/shows/month-only-show/">Month-only show</a></h4></article>
      </section>
    </div>
  `;
  await page.route(
    "**/fixtures/nearby-shows.html",
    (route) =>
      route.fulfill({
        contentType: "text/html; charset=utf-8",
        body: fixture,
      }),
    { times: 1 },
  );
  await page.goto("/fixtures/nearby-shows.html");
  await expect(page.locator("[data-nearby-shows]")).toBeVisible();
}

test("the ZIP finder filters locally, clears cleanly, and keeps a safe fallback", async ({
  page,
}) => {
  let indexRequests = 0;
  await page.route("**/fixtures/zip-centroids.csv", async (route) => {
    indexRequests += 1;
    await route.fulfill({ contentType: "text/csv", body: ZIP_FIXTURE });
  });
  await loadNearbyFixture(page);

  const cards = page.locator(".show-card");
  const months = page.locator(".visit-month");
  const firstDay = page.locator('time[datetime="2027-01-30"]:has([data-calendar-show])');
  const secondDay = page.locator('time[datetime="2027-01-31"]:has([data-calendar-show])');
  const input = page.getByLabel("U.S. ZIP code");
  const status = page.getByRole("status");
  const results = page.locator("[data-nearby-shows-results]");
  await expect(results).toHaveAttribute("aria-label", "Nearby shows");
  await input.fill("11111");
  await page.getByRole("button", { name: "Find nearby shows" }).click();

  await expect(status).toHaveText(
    /3 upcoming shows are within 10 miles of 11111\. 1 upcoming show has no mapped location\./,
  );
  await expect(results).toBeVisible();
  const resultItems = results.getByRole("listitem");
  await expect(resultItems).toHaveCount(3);
  await expect(resultItems.nth(0)).toContainText("Schaumburg Public Library");
  await expect(resultItems.nth(0)).toContainText("Schaumburg, IL");
  await expect(resultItems.nth(0)).toContainText("January 30-31, 2027");
  await expect(resultItems.nth(0)).toContainText("3.5 miles away");
  await expect(resultItems.nth(0).getByRole("link")).toHaveAttribute(
    "href",
    "/shows/2027-01-schaumburg/",
  );
  await expect(resultItems.nth(1)).toContainText("Member show");
  await expect(resultItems.nth(1)).toContainText("Members Garden, IL");
  await expect(resultItems.nth(1)).toContainText("January 31, 2027");
  await expect(resultItems.nth(1)).toContainText("Open only to host members with timed tickets.");
  await expect(resultItems.nth(1).getByRole("link")).toHaveAttribute("href", "/shows/member-show/");
  await expect(resultItems.nth(2)).toContainText("Arlington Heights Memorial Library");
  await expect(resultItems.nth(2)).toContainText("Arlington Heights, IL");
  await expect(resultItems.nth(2)).toContainText("February 6-7, 2027");
  await expect(resultItems.nth(2)).toContainText("6.9 miles away");
  await expect(resultItems.nth(2).getByRole("link")).toHaveAttribute(
    "href",
    "/shows/2027-02-arlington-heights/",
  );
  const schaumburgCards = page.locator('.show-card[data-show-id="schaumburg"]');
  await expect(schaumburgCards).toHaveCount(2);
  for (const card of await schaumburgCards.all()) await expect(card).toBeVisible();
  await expect(page.locator('.show-card[data-show-id="arlington-heights"]')).toBeVisible();
  await expect(page.locator('.show-card[data-show-id="far"]')).toBeHidden();
  await expect(page.locator('.show-card[data-show-id="member"]')).toBeVisible();
  await expect(months.last()).toBeHidden();
  await expect(firstDay).not.toHaveClass(/show-calendar__day--show/);
  await expect(secondDay).toHaveClass(/show-calendar__day--show/);
  await expect(secondDay.getByText("Member show")).toBeVisible();
  expect(new URL(page.url()).search).toBe("");
  expect(indexRequests).toBe(1);

  await page.getByRole("button", { name: "Show all upcoming shows" }).click();
  await expect(status).toHaveText("Showing all upcoming shows.");
  await expect(results).toBeHidden();
  await expect(results).toBeEmpty();
  await expect(input).toBeFocused();
  await expect(months.last()).toBeVisible();
  await expect(firstDay).toHaveClass(/show-calendar__day--show/);
  await expect(secondDay.getByText("Member show")).toBeVisible();

  await input.fill("99999");
  await page.getByRole("button", { name: "Find nearby shows" }).click();
  await expect(status).toHaveText(/ZIP code 99999 is not in the local location data/);
  await expect(results).toBeHidden();
  await expect(results).toBeEmpty();
  for (const card of await cards.all()) await expect(card).toBeVisible();
  expect(indexRequests).toBe(1);

  await page.unroute("**/fixtures/zip-centroids.csv");
  await page.route("**/fixtures/zip-centroids.csv", (route) => route.fulfill({ status: 503 }));
  await loadNearbyFixture(page);
  await page.getByLabel("U.S. ZIP code").fill("11111");
  await page.getByRole("button", { name: "Find nearby shows" }).click();
  await expect(page.getByRole("status")).toHaveText(
    "Nearby search is unavailable right now. Showing all upcoming shows.",
  );
  await expect(page.locator("[data-nearby-shows-results]")).toBeHidden();
  for (const card of await page.locator(".show-card").all()) await expect(card).toBeVisible();
  expect(new URL(page.url()).search).toBe("");
});

test("the library map leads to a branch, directions, and its show", async ({ browser, page }) => {
  await page.goto("/shows/library-map/");
  const marker = page.locator('.library-map__marker[href*="#library-venue-"]').first();
  const branchUrl = new URL((await marker.getAttribute("href"))!, page.url());
  await expect(page.locator(".library-map__legend-note")).toContainText("Pale color");
  const routeShields = await page.locator(".library-map__road-shield > title").allTextContents();
  expect(routeShields).toEqual(expect.arrayContaining(["I-290", "I-355", "IL-53"]));
  await expect(page.locator(".library-map__district--host").first()).toBeVisible();
  await expect(page.getByRole("list", { name: "Library show regions" })).toContainText(
    "Northwest Suburbs",
  );
  const tooltip = page.locator(".library-map__tooltip");
  const libraryName = (await marker.getAttribute("aria-label"))!;
  await marker.hover();
  await expect(tooltip).toHaveText(libraryName);
  await expect(tooltip).toBeVisible();
  await tooltip.hover();
  await expect(tooltip).toBeVisible();
  await page.mouse.move(0, 0);
  await expect(tooltip).toBeHidden();

  await marker.focus();
  await expect(tooltip).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(tooltip).toBeHidden();
  await expect(marker).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(branchUrl.href);

  const branch = page.getByRole("article").and(page.locator(branchUrl.hash));
  await expect(branch).toBeFocused();
  await expect(branch.getByRole("link", { name: /^Directions to/ })).toHaveAttribute(
    "href",
    /^https:\/\/www\.google\.com\/maps\/dir\/\?api=1&destination=/,
  );
  const showLink = branch.getByRole("list").getByRole("link").first();
  await expect(showLink).toBeVisible();
  await showLink.click();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/shows/library-map/");
  const directoryLink = page.getByRole("link", { name: "Open the library show directory" });
  await directoryLink.click();
  await expect(page).toHaveURL(/\/shows\/library-directory\/$/);
  await expect(
    page.getByRole("heading", { name: "Library show directory", level: 1 }),
  ).toBeVisible();
  await page.goto("/shows/library-map/");
  const geneva = page.getByRole("link", { name: /^Geneva Public Library/ });
  await expect(geneva).toHaveCount(1);
  await geneva.click();
  await expect(page).toHaveURL(/\/shows\/library-directory\/#library-town-geneva$/);
  for (const [branchName, street] of [
    ["Geneva Public Library - James Street", "127 James St"],
    ["Geneva Public Library - Seventh Street", "227 S Seventh St"],
  ] as const) {
    const card = page.getByRole("article", { name: branchName, exact: true });
    await expect(card.getByRole("heading", { name: "Past shows" })).toBeVisible();
    await expect(
      card.getByRole("link", { name: `Directions to ${street}`, exact: false }),
    ).toBeVisible();
    await expect(card.getByRole("list").getByRole("link").first()).toBeVisible();
  }

  const noJavaScript = await browser.newContext({ javaScriptEnabled: false });
  const noJavaScriptPage = await noJavaScript.newPage();
  await noJavaScriptPage.goto("/shows/");
  await expect(noJavaScriptPage.locator(".show-list .show-card").first()).toBeVisible();
  await expect(noJavaScriptPage.locator("[data-nearby-shows]")).toBeHidden();
  await noJavaScriptPage.goto("/shows/library-map/");
  await noJavaScriptPage.getByRole("link", { name: "Open the library show directory" }).click();
  await expect(noJavaScriptPage).toHaveURL(/\/shows\/library-directory\/$/);
  await expect(
    noJavaScriptPage.getByRole("heading", { name: "Library show directory", level: 1 }),
  ).toBeVisible();
  const jamesStreet = noJavaScriptPage.getByRole("article", {
    name: "Geneva Public Library - James Street",
    exact: true,
  });
  const earliestShow = jamesStreet.getByRole("link", { name: /Feb 12-13, 2005/i });
  await expect(earliestShow).toBeHidden();
  await jamesStreet.getByText(/^Earlier dates/).click();
  await expect(earliestShow).toBeVisible();
  await earliestShow.click();
  await expect(noJavaScriptPage).toHaveURL(/\/shows\/2005-02-geneva\/$/);
  await noJavaScript.close();

  const touch = await browser.newContext({
    hasTouch: true,
    viewport: { width: 390, height: 844 },
  });
  const touchPage = await touch.newPage();
  await touchPage.goto("/shows/library-map/");
  const touchMarker = touchPage.locator(".library-map__marker").first();
  const touchTarget = new URL((await touchMarker.getAttribute("href"))!, touchPage.url());
  await touchMarker.tap();
  await expect(touchPage).toHaveURL(touchTarget.href);
  expect(
    await touchPage.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth),
  ).toBe(true);
  await touch.close();
});

test("the Glenside Library pin opens its December show from the directory", async ({ page }) => {
  await page.goto("/shows/library-map/");
  await page.getByRole("link", { name: "Glenside Library", exact: true }).click();
  const card = page.getByRole("article", { name: "Glenside Library", exact: true });
  await expect(card).toContainText("25 E Fullerton Ave");
  await card.getByRole("link", { name: "Dec 12-13, 2026" }).click();
  await expect(page).toHaveURL(/\/shows\/2026-12-glendale_heights\/$/);
});

test("show pages pair their real venue with a compact local map", async ({ browser }) => {
  const desktop = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const desktopPage = await desktop.newPage();
  await desktopPage.goto("/shows/2025-09-barrington/");

  const record = desktopPage.locator(".show-record");
  const leadPhoto = record.locator(".show-photo--lead");
  const venue = desktopPage.getByRole("complementary", { name: "Show venue" });
  await expect(record.locator(".show-intro__facts")).toContainText("September 6 - 7, 2025");
  await expect(leadPhoto).toBeVisible();
  await expect(venue).toBeVisible();
  await expect(venue.locator("svg.show-venue__map")).toBeVisible();
  await expect(venue.locator(".show-venue__pin:not(.show-venue__pin--approximate)")).toBeVisible();
  const mapAssetHref = await venue.locator(".show-venue__map image").getAttribute("href");
  expect(mapAssetHref).not.toBeNull();
  const mapAsset = await desktopPage.request.get(new URL(mapAssetHref!, desktopPage.url()).href);
  expect(mapAsset.ok()).toBe(true);
  expect(mapAsset.headers()["content-type"]).toContain("image/svg+xml");
  await expect(venue).toContainText("Barrington Area Library");
  await expect(venue).toContainText("505 N Northwest Hwy, Barrington, IL 60010");
  await expect(venue.getByRole("link", { name: /directions/i })).toHaveAttribute(
    "href",
    /^https:\/\/www\.google\.com\/maps\/dir\/\?api=1&destination=/,
  );

  const [leadPhotoBox, venueBox] = await Promise.all([
    leadPhoto.boundingBox(),
    venue.boundingBox(),
  ]);
  expect(leadPhotoBox).not.toBeNull();
  expect(venueBox).not.toBeNull();
  expect(venueBox!.x).toBeGreaterThan(leadPhotoBox!.x);
  await desktop.close();

  const phone = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  const phonePage = await phone.newPage();
  await phonePage.goto("/shows/2025-09-barrington/");
  const phoneRecord = phonePage.locator(".show-record");
  const phoneMedia = phoneRecord.locator(".show-intro__media");
  const phoneVenue = phonePage.getByRole("complementary", { name: "Show venue" });
  await expect(phoneMedia).toBeVisible();
  await expect(phoneVenue).toBeVisible();
  const [mediaBox, phoneVenueBox] = await Promise.all([
    phoneMedia.boundingBox(),
    phoneVenue.boundingBox(),
  ]);
  expect(mediaBox).not.toBeNull();
  expect(phoneVenueBox).not.toBeNull();
  expect(phoneVenueBox!.y).toBeGreaterThanOrEqual(mediaBox!.y + mediaBox!.height);
  expect(
    await phonePage.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth),
  ).toBe(true);

  await phone.close();
});
