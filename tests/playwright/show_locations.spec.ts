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
    </search>
    <div class="show-list">
      <section class="visit-month">
        <article class="show-card" data-show-id="near" data-zip-eligible data-show-lat="41.0500"
          data-show-lon="-88.0000"><h2>Near show</h2></article>
        <article class="show-card" data-show-id="far" data-zip-eligible data-show-lat="41.2000"
          data-show-lon="-88.0000"><h2>Far show</h2></article>
        <article class="show-card" data-show-id="member"><h2>Member show</h2></article>
        <time class="show-calendar__day--show" datetime="2027-01-30">30
          <span data-calendar-show="far">Far show</span>
        </time>
        <time class="show-calendar__day--show" datetime="2027-01-31">31
          <span data-calendar-show="near">Near show</span>
          <span data-calendar-show="member">Member show</span>
        </time>
      </section>
      <section class="visit-month">
        <article class="show-card" data-show-id="near" data-zip-eligible data-show-lat="41.0500"
          data-show-lon="-88.0000"><h2>Near show continued</h2></article>
      </section>
      <section class="visit-month">
        <article class="show-card" data-show-id="unmapped" data-zip-eligible><h2>Unmapped show</h2></article>
        <article class="show-card" data-show-id="month-only"><h2>Month-only show</h2></article>
      </section>
    </div>
  `;
  await page.route(
    "**/fixtures/nearby-shows.html",
    (route) =>
      route.fulfill({
        contentType: "text/html",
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
  const firstDay = page.locator('time[datetime="2027-01-30"]');
  const secondDay = page.locator('time[datetime="2027-01-31"]');
  const input = page.getByLabel("U.S. ZIP code");
  const status = page.getByRole("status");
  await input.fill("11111");
  await page.getByRole("button", { name: "Find nearby shows" }).click();

  await expect(status).toHaveText(
    /1 upcoming show is within 10 miles of 11111\. 1 upcoming show has no mapped location\./,
  );
  await expect(page.getByRole("heading", { name: "Near show", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Near show continued" })).toBeVisible();
  await expect(page.getByText(/miles away/)).toHaveCount(2);
  await expect(page.getByRole("heading", { name: "Far show" })).toBeHidden();
  await expect(page.getByRole("heading", { name: "Member show" })).toBeHidden();
  await expect(months.last()).toBeHidden();
  await expect(firstDay).not.toHaveClass(/show-calendar__day--show/);
  await expect(secondDay).toHaveClass(/show-calendar__day--show/);
  await expect(secondDay.getByText("Member show")).toBeHidden();
  expect(new URL(page.url()).search).toBe("");
  expect(indexRequests).toBe(1);

  await page.getByRole("button", { name: "Show all upcoming shows" }).click();
  await expect(status).toHaveText("Showing all upcoming shows.");
  await expect(input).toBeFocused();
  await expect(months.last()).toBeVisible();
  await expect(firstDay).toHaveClass(/show-calendar__day--show/);
  await expect(secondDay.getByText("Member show")).toBeVisible();

  await input.fill("99999");
  await page.getByRole("button", { name: "Find nearby shows" }).click();
  await expect(status).toHaveText(/ZIP code 99999 is not in the local location data/);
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
  for (const card of await page.locator(".show-card").all()) await expect(card).toBeVisible();
  expect(new URL(page.url()).search).toBe("");
});

test("the library map leads to a branch, directions, and its show", async ({ browser, page }) => {
  await page.goto("/shows/library-map/");
  const marker = page.locator('.library-map__marker[href^="#library-venue-"]').first();
  const branchHash = await marker.getAttribute("href");
  await expect(page.getByRole("list", { name: "Map key" })).toContainText("Library service area");
  await expect(page.locator(".library-map__district--host").first()).toBeVisible();
  await marker.focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(new RegExp(`${branchHash}$`));

  const branch = page.locator(branchHash!);
  await expect(branch).toBeFocused();
  await expect(branch.getByRole("link", { name: /^Directions to/ })).toHaveAttribute(
    "href",
    /^https:\/\/www\.google\.com\/maps\/dir\/\?api=1&destination=/,
  );
  const showLink = branch.locator(".library-map__shows a").first();
  await expect(showLink).toBeVisible();
  await showLink.click();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/shows/library-map/");
  const directoryLink = page.getByRole("link", { name: "Find a town in the list" });
  await directoryLink.click();
  await expect(page.getByRole("heading", { name: "Library show directory" })).toBeFocused();

  const noJavaScript = await browser.newContext({ javaScriptEnabled: false });
  const noJavaScriptPage = await noJavaScript.newPage();
  await noJavaScriptPage.goto("/shows/");
  await expect(noJavaScriptPage.locator(".show-list .show-card").first()).toBeVisible();
  await expect(noJavaScriptPage.locator("[data-nearby-shows]")).toBeHidden();
  await noJavaScriptPage.goto("/shows/library-map/");
  await noJavaScriptPage.getByRole("link", { name: "Find a town in the list" }).click();
  await expect(
    noJavaScriptPage.getByRole("heading", { name: "Library show directory" }),
  ).toBeFocused();
  await noJavaScript.close();

  const touch = await browser.newContext({
    hasTouch: true,
    viewport: { width: 390, height: 844 },
  });
  const touchPage = await touch.newPage();
  await touchPage.goto("/shows/library-map/");
  const touchMarker = touchPage.locator(".library-map__marker").first();
  const touchHash = await touchMarker.getAttribute("href");
  await touchMarker.tap();
  await expect(touchPage).toHaveURL(new RegExp(`${touchHash}$`));
  expect(
    await touchPage.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth),
  ).toBe(true);
  await touch.close();
});
