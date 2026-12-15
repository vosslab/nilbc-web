import { expect, test, type Page } from "@playwright/test";

// Selector contract: site_src/assets/nearby_shows.js and site_hooks/library_map.py.
// The ZIP fixture stays inline so its location and expected distance are part of this behavior test.
const ZIP_FIXTURE = `zip,lat,lon
11111,41.0000,-88.0000
22222,40.0000,-89.0000
`;

test("the dedicated ZIP finder starts blank and fills with matching standard cards", async ({
  page,
}) => {
  let indexRequest = "";
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/shows/nearby/");

  await expect(
    page.getByRole("heading", { name: "Find a show near you by ZIP code", level: 1 }),
  ).toBeVisible();
  const ribbon = page.getByRole("navigation", { name: "Explore shows" });
  await expect(ribbon.getByText("Find by ZIP code", { exact: true })).toHaveAttribute(
    "aria-current",
    "page",
  );
  const zipInput = page.getByRole("textbox", { name: "U.S. ZIP code" });
  await expect(zipInput).toHaveValue("");
  await ribbon.getByRole("link", { name: "Upcoming shows", exact: true }).click();
  await expect(page).toHaveURL(/\/shows\/$/);
  await ribbon.getByRole("link", { name: "Find by ZIP code", exact: true }).click();
  await expect(page).toHaveURL(/\/shows\/nearby\/$/);
  const finder = page.locator("[data-nearby-shows]");
  await expect(finder).toBeVisible();
  const results = page.locator("[data-nearby-shows-results]");
  const grid = results.locator("[data-nearby-shows-grid]");
  await expect(results).toBeHidden();
  await expect(grid.locator(".upcoming-show")).toHaveCount(0);
  await expect(page.locator("article.upcoming-show")).toHaveCount(0);

  const template = page.locator("template[data-nearby-shows-cards]");
  await expect(template).toHaveCount(1);
  const templateCards = await template.evaluate((element: HTMLTemplateElement) =>
    [...element.content.querySelectorAll<HTMLElement>("article.upcoming-show")].map((card) => ({
      latitude: card.dataset.showLat,
      longitude: card.dataset.showLon,
      href: card
        .querySelector<HTMLAnchorElement>(".upcoming-show__heading h3 a")
        ?.getAttribute("href"),
      mapHref: card
        .querySelector<HTMLAnchorElement>(".upcoming-show__map-link")
        ?.getAttribute("href"),
      hasMap: card.querySelector(".show-venue__map") !== null,
      hasCalendar: card.querySelector(".upcoming-show__calendar") !== null,
      hasAccess: card.querySelector(".upcoming-show__access") !== null,
    })),
  );
  expect(templateCards.length).toBeGreaterThan(0);
  expect(templateCards.every((card) => card.href?.match(/^\.\.\/[^/]+\/$/))).toBe(true);
  expect(templateCards.every((card) => card.hasCalendar)).toBe(true);
  const mappedTemplateCards = templateCards.filter((card) => card.hasMap);
  expect(mappedTemplateCards.length).toBeGreaterThan(0);
  expect(mappedTemplateCards.every((card) => card.mapHref === card.href)).toBe(true);
  expect(mappedTemplateCards.every((card) => card.latitude && card.longitude)).toBe(true);
  const eligibleCard = mappedTemplateCards.find((card) => card.latitude && card.longitude);
  expect(eligibleCard).toBeDefined();
  const latitude = eligibleCard!.latitude;
  const longitude = eligibleCard!.longitude;
  const showPath = new URL(eligibleCard!.href!, page.url()).pathname;

  const centroidResponse = await page.request.get("/assets/data/zip_centroids.csv");
  expect(centroidResponse.status()).toBe(200);

  await page.route("**/assets/data/zip_centroids.csv", async (route) => {
    indexRequest = new URL(route.request().url()).pathname;
    await route.fulfill({
      contentType: "text/csv",
      body: `zip,lat,lon\n11111,${latitude},${longitude}\n`,
    });
  });
  await expect(zipInput).toBeInViewport();
  await zipInput.fill("11111");
  await page.getByRole("button", { name: "Find shows" }).click();

  await expect(finder.getByRole("status")).toContainText("within 10 miles of 11111");
  await expect(results).toBeVisible();
  const resultCard = grid.locator("article.upcoming-show").first();
  await expect(resultCard).toBeVisible();
  await expect(resultCard.locator(".upcoming-show__heading h3 a")).toHaveAttribute(
    "href",
    eligibleCard!.href!,
  );
  await expect(resultCard.locator(".show-venue__map")).toBeVisible();
  await expect(resultCard.locator(".upcoming-show__map-link")).toHaveAttribute(
    "href",
    eligibleCard!.href!,
  );
  await expect(resultCard.locator(".upcoming-show__calendar")).toBeVisible();
  await expect(resultCard.locator(".upcoming-show__distance")).toContainText("miles away");
  const resultHref = await resultCard.locator(".upcoming-show__heading h3 a").getAttribute("href");
  expect(resultHref).not.toBeNull();
  expect(new URL(resultHref!, page.url()).pathname).toBe(showPath);
  expect(indexRequest).toBe("/assets/data/zip_centroids.csv");

  await page.goto("/");
  await expect(
    page.getByRole("link", { name: "Find a show near you by ZIP code", exact: true }),
  ).toHaveAttribute("href", /shows\/nearby\/$/);
  await page.goto("/shows/");
  await expect(
    page.getByRole("link", { name: "Find a show near you by ZIP code", exact: true }),
  ).toHaveAttribute("href", /nearby\/$/);
});

async function expectEqualCardGeometry(page: Page, width: number): Promise<void> {
  await page.setViewportSize({ width, height: 844 });
  await page.evaluate(() => document.fonts.ready);
  const cards = page.locator(".upcoming-show");
  await expect(cards.first()).toBeVisible();
  expect(await cards.count()).toBeGreaterThan(0);

  const cardBoxes = await cards.evaluateAll((elements) =>
    elements.map((element) => element.getBoundingClientRect().toJSON()),
  );
  const firstCardBox = cardBoxes[0];
  for (const box of cardBoxes) {
    expect(Math.abs(box.width - firstCardBox.width)).toBeLessThan(1);
    expect(Math.abs(box.height - firstCardBox.height)).toBeLessThan(1);
  }
  expect(
    await cards.evaluateAll((elements) =>
      elements.every((element) => element.scrollHeight <= element.clientHeight + 1),
    ),
  ).toBe(true);

  const mappedCard = cards
    .filter({ has: page.locator(".upcoming-show__calendar") })
    .filter({ has: page.locator(".show-venue") })
    .first();
  await expect(mappedCard.locator(".upcoming-show__heading > :first-child")).toHaveRole("heading");
  await expect(mappedCard.getByRole("heading", { level: 3 })).toBeVisible();
  await expect(mappedCard.locator(".upcoming-show__dates time").first()).toBeVisible();
  await expect(mappedCard.locator(".upcoming-show__calendar")).toBeVisible();
  const details = mappedCard.locator(".upcoming-show__details");
  const address = details.locator("> .show-venue__address");
  await expect(address).toBeVisible();
  const detailsBox = await details.boundingBox();
  const addressBox = await address.boundingBox();
  expect(detailsBox).not.toBeNull();
  expect(addressBox).not.toBeNull();
  expect(addressBox!.width / detailsBox!.width).toBeGreaterThan(0.9);
  const directions = address.getByRole("link");
  await expect(directions).toHaveText(/.+/);
  await expect(directions).toHaveAttribute(
    "href",
    /^https:\/\/www\.google\.com\/maps\/dir\/\?api=1&destination=/,
  );
  expect(await mappedCard.getAttribute("data-region")).not.toBeNull();
  const titleHref = await mappedCard
    .getByRole("heading", { level: 3 })
    .getByRole("link")
    .getAttribute("href");
  const mapLink = mappedCard.locator(".upcoming-show__map-link");
  await expect(mapLink).toHaveAccessibleName(/view show details/i);
  await expect(mapLink).toHaveAttribute("href", titleHref!);

  const mapAssetHref = await mappedCard.locator(".show-venue__map image").getAttribute("href");
  expect(mapAssetHref).not.toBeNull();
  const mapAsset = await page.request.get(new URL(mapAssetHref!, page.url()).href);
  expect(mapAsset.ok()).toBe(true);
  const mappedCards = cards
    .filter({ has: page.locator(".upcoming-show__calendar") })
    .filter({ has: page.locator("svg.show-venue__map") });
  const visualLayout = await mappedCards.evaluateAll((elements) =>
    elements.map((card) => {
      const box = (selector: string): DOMRect | undefined =>
        card.querySelector<HTMLElement>(selector)?.getBoundingClientRect();
      const map = card.querySelector<SVGSVGElement>("svg.show-venue__map");
      const viewBox = map?.viewBox.baseVal;
      const mapBox = box("svg.show-venue__map");
      const calendarBox = box(".upcoming-show__calendar");
      const detailsBox = box(".upcoming-show__details");
      return {
        map: mapBox && {
          left: mapBox.left,
          top: mapBox.top,
          width: mapBox.width,
          height: mapBox.height,
        },
        calendar: calendarBox && {
          top: calendarBox.top,
          width: calendarBox.width,
          height: calendarBox.height,
        },
        details: detailsBox && {
          right: detailsBox.right,
        },
        intrinsicRatio: viewBox ? viewBox.width / viewBox.height : null,
      };
    }),
  );
  expect(visualLayout.length).toBeGreaterThan(0);
  for (const layout of visualLayout) {
    expect(layout.map).not.toBeNull();
    expect(layout.calendar).not.toBeNull();
    expect(layout.details).not.toBeNull();
    expect(layout.intrinsicRatio).not.toBeNull();
    const map = layout.map!;
    const calendar = layout.calendar!;
    const details = layout.details!;
    expect(map.top).toBeLessThanOrEqual(calendar.top + 1);
    expect(map.left).toBeGreaterThanOrEqual(details.right - 1);
    expect(Math.abs(map.width / map.height - layout.intrinsicRatio!)).toBeLessThan(0.03);
  }
  const calendarBoxes = visualLayout.map((layout) => layout.calendar!);
  const firstCalendar = calendarBoxes[0];
  expect(firstCalendar).toBeDefined();
  if (!firstCalendar) {
    throw new Error("Mapped upcoming-show cards need a calendar frame.");
  }
  for (const box of calendarBoxes) {
    expect(Math.abs(box.width - firstCalendar.width)).toBeLessThan(1);
    expect(Math.abs(box.height - firstCalendar.height)).toBeLessThan(1);
  }
  const calendarsFit = await mappedCards
    .locator(".upcoming-show__calendar")
    .evaluateAll((calendars) =>
      calendars.every((calendar) => {
        const days = calendar.querySelector(".show-calendar__days");
        return Boolean(
          days && days.getBoundingClientRect().bottom <= calendar.getBoundingClientRect().bottom,
        );
      }),
    );
  expect(calendarsFit).toBe(true);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
}

test("Visit gives every upcoming show its own compact, mapped card", async ({ page }) => {
  await page.goto("/shows/");
  await expectEqualCardGeometry(page, 320);
  await expectEqualCardGeometry(page, 390);
  await expectEqualCardGeometry(page, 1440);
  const localCard = page.locator('.upcoming-show[data-show-id="2027-02-bensenville"]');
  const localPin = localCard.locator(".show-venue__pin:not(.show-venue__pin--approximate)");
  await expect(localPin).toHaveAttribute("r", "20");
  const localMapHref = await localCard.locator(".show-venue__map image").getAttribute("href");
  expect(localMapHref).not.toBeNull();
  const localMap = await page.request.get(new URL(localMapHref!, page.url()).href);
  expect(localMap.ok()).toBe(true);
  const localMapSvg = await localMap.text();
  for (const county of ["McHenry", "Lake", "Kane", "Kendall", "Will"]) {
    expect(localMapSvg).toContain(">" + county + "</text>");
    expect(localMapSvg).not.toContain(">" + county + " County</text>");
  }
  expect(localMapSvg).toContain(".venue-map__county-label{fill:var(--label);font:600 24px");
  const mapLink = page.locator(".upcoming-show__map-link").first();
  const href = await mapLink.getAttribute("href");
  expect(href).not.toBeNull();
  const destination = new URL(href!, page.url()).pathname;
  await mapLink.click();
  await expect(page).toHaveURL(destination);
});

test("upcoming shows offer accurate calendar downloads and Google Calendar links", async ({
  page,
}) => {
  const cardHours = "Sat: Morning and afternoon · Sun: Afternoon";
  const calendarHours = "Visitor hours: Saturday: Morning and afternoon · Sunday: Afternoon";
  await page.goto("/shows/");
  const elkCard = page.locator('.upcoming-show[data-show-id="2027-05-elk_grove_village"]');
  await expect(elkCard.locator(".upcoming-show__hours")).toHaveText(cardHours);
  await expect(elkCard).toBeVisible();
  const cardDownload = elkCard.locator("a.upcoming-show__calendar-download[download]");
  await expect(cardDownload).toHaveAccessibleName(/Elk Grove Village Public Library/);
  const downloadIcon = cardDownload.locator('img[src*="calendar-download.svg"]');
  await expect(downloadIcon).toHaveAttribute("alt", "");
  const iconSrc = await downloadIcon.getAttribute("src");
  expect(iconSrc).not.toBeNull();
  expect(new URL(iconSrc!, page.url()).pathname).toBe("/assets/calendar-download.svg");
  const calendarTooltip = elkCard.locator(".upcoming-show__calendar-tooltip");
  await expect(calendarTooltip).toBeHidden();
  await cardDownload.hover();
  await expect(calendarTooltip).toHaveText("Download iCalendar file (.ics)");
  await expect(calendarTooltip).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(calendarTooltip).toBeHidden();
  await cardDownload.focus();
  await expect(calendarTooltip).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(calendarTooltip).toBeHidden();
  const cardHref = await cardDownload.getAttribute("href");
  expect(cardHref).not.toBeNull();
  expect(new URL(cardHref!, page.url()).pathname).toBe(
    "/assets/calendars/2027-05-elk_grove_village.ics",
  );

  const downloadStarted = page.waitForEvent("download");
  await cardDownload.click();
  const download = await downloadStarted;
  expect(await download.failure()).toBeNull();
  expect(download.suggestedFilename()).toBe("2027-05-elk_grove_village.ics");

  const calendarResponse = await page.request.get(new URL(cardHref!, page.url()).href);
  expect(calendarResponse.ok()).toBe(true);
  const calendar = (await calendarResponse.text()).replace(/\r?\n[ \t]/g, "");
  expect(calendar).toContain("BEGIN:VCALENDAR\r\n");
  expect(calendar).toContain("DTSTART;VALUE=DATE:20270515");
  expect(calendar).toContain("DTEND;VALUE=DATE:20270517");
  expect(calendar).toContain("LOCATION:1001 Wellington Ave\\, Elk Grove Village\\, IL 60007");
  expect(calendar).toContain(calendarHours);

  await page.goto("/shows/2027-05-elk_grove_village/");
  await expect(page.locator(".show-intro__facts").getByText(cardHours)).toBeVisible();
  const detailCalendar = page.locator(".show-record__calendar .show-calendar");
  await expect(detailCalendar).toBeVisible();
  await expect(page.locator("details .show-record__calendar")).toHaveCount(0);
  const detailLinks = page.locator(".show-record__calendar-links");
  await expect(detailLinks).toBeVisible();
  const detailDownload = detailLinks.getByRole("link", { name: "Download calendar file (.ics)" });
  await expect(detailDownload).toHaveAttribute("download", "");
  const detailHref = await detailDownload.getAttribute("href");
  expect(new URL(detailHref!, page.url()).pathname).toBe(
    "/assets/calendars/2027-05-elk_grove_village.ics",
  );
  const google = detailLinks.getByRole("link", { name: "Add to Google Calendar" });
  const googleHref = await google.getAttribute("href");
  const googleUrl = new URL(googleHref!);
  expect(googleUrl.origin).toBe("https://calendar.google.com");
  expect(googleUrl.searchParams.get("action")).toBe("TEMPLATE");
  expect(googleUrl.searchParams.get("dates")).toBe("20270515/20270517");
  expect(googleUrl.searchParams.get("text")).toBe("Elk Grove Village Public Library");
  expect(googleUrl.searchParams.get("location")).toBe(
    "1001 Wellington Ave, Elk Grove Village, IL 60007",
  );
  expect(googleUrl.searchParams.get("details")).toContain(calendarHours);

  await page.goto("/shows/2022-10-elk_grove_village/");
  await expect(page.locator(".show-record__calendar-links")).toHaveCount(0);

  await page.goto("/shows/");
  const tinleyCard = page.locator('.upcoming-show[data-show-id="2028-11-tinley_park"]');
  await expect(tinleyCard).toBeVisible();
  await expect(tinleyCard.getByRole("button", { name: /dates to be announced/i })).toBeDisabled();
  await page.goto("/shows/2028-11-tinley_park/");
  await expect(page.locator(".show-record__calendar-links")).toHaveCount(0);
});

async function loadNearbyFixture(page: Page): Promise<void> {
  const fixture = `
    <search data-nearby-shows hidden>
      <form data-nearby-shows-form data-zip-index="/fixtures/zip-centroids.csv">
        <label for="nearby-zip">U.S. ZIP code</label>
        <input id="nearby-zip" name="zip" pattern="[0-9]{5}" required>
        <button type="submit">Find shows</button>
        <button type="button" data-nearby-shows-clear hidden>Clear search</button>
        <p data-nearby-shows-status role="status"></p>
      </form>
    </search>
    <section data-nearby-shows-results hidden aria-label="Nearby shows">
      <div data-nearby-shows-grid></div>
    </section>
    <template data-nearby-shows-cards>
      <article class="upcoming-show" data-show-id="arlington-heights" data-show-lat="41.1000" data-show-lon="-88.0000">
        <header class="upcoming-show__heading"><h3><a href="/shows/2027-02-arlington-heights/">Arlington Heights Memorial Library</a></h3></header>
        <div class="upcoming-show__body"><div class="upcoming-show__details"><p class="upcoming-show__dates"><time datetime="2027-02-06">February 6-7, 2027</time></p></div><aside class="show-venue"><a class="upcoming-show__map-link" href="/shows/2027-02-arlington-heights/" aria-label="View show details for Arlington Heights Memorial Library"><svg class="show-venue__map"></svg></a></aside><div class="upcoming-show__calendar">February 2027</div></div>
      </article>
      <article class="upcoming-show" data-show-id="schaumburg" data-show-lat="41.0500" data-show-lon="-88.0000">
        <header class="upcoming-show__heading"><h3><a href="/shows/2027-01-schaumburg/">Schaumburg Public Library</a></h3></header>
        <div class="upcoming-show__body"><div class="upcoming-show__details"><p class="upcoming-show__dates"><time datetime="2027-01-30">January 30-31, 2027</time></p></div><aside class="show-venue"><a class="upcoming-show__map-link" href="/shows/2027-01-schaumburg/" aria-label="View show details for Schaumburg Public Library"><svg class="show-venue__map"></svg></a></aside><div class="upcoming-show__calendar">January 2027</div></div>
      </article>
      <article class="upcoming-show" data-show-id="far" data-show-lat="41.2000" data-show-lon="-88.0000">
        <header class="upcoming-show__heading"><h3><a href="/shows/2027-01-far/">Far show</a></h3></header>
        <div class="upcoming-show__body"><div class="upcoming-show__details"><p class="upcoming-show__dates"><time datetime="2027-01-30">January 30, 2027</time></p></div><aside class="show-venue"><a class="upcoming-show__map-link" href="/shows/2027-01-far/" aria-label="View show details for Far show"><svg class="show-venue__map"></svg></a></aside><div class="upcoming-show__calendar">January 2027</div></div>
      </article>
      <article class="upcoming-show" data-show-id="member" data-show-lat="41.0750" data-show-lon="-88.0000">
        <header class="upcoming-show__heading"><h3><a href="/shows/member-show/">Member show</a></h3></header>
        <div class="upcoming-show__body"><div class="upcoming-show__details"><p class="upcoming-show__dates"><time datetime="2027-01-31">January 31, 2027</time></p><p class="upcoming-show__access"><strong>Open only to host members with timed tickets.</strong></p></div><aside class="show-venue"><a class="upcoming-show__map-link" href="/shows/member-show/" aria-label="View show details for Member show"><svg class="show-venue__map"></svg></a></aside><div class="upcoming-show__calendar">January 2027</div></div>
      </article>
      <article class="upcoming-show" data-show-id="unmapped">
        <header class="upcoming-show__heading"><h3><a href="/shows/unmapped/">Unmapped show</a></h3></header>
      </article>
    </template>
    <script src="/assets/nearby_shows.js"></script>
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

  const input = page.getByLabel("U.S. ZIP code");
  const status = page.getByRole("status");
  const results = page.locator("[data-nearby-shows-results]");
  const grid = results.locator("[data-nearby-shows-grid]");
  await expect(results).toBeHidden();
  await expect(grid.locator("article.upcoming-show")).toHaveCount(0);
  await input.fill("11111");
  await page.getByRole("button", { name: "Find shows" }).click();

  await expect(status).toHaveText(
    "3 upcoming shows are within 10 miles of 11111. 1 upcoming dated show has no verified map location.",
  );
  await expect(results).toBeVisible();
  const resultCards = grid.locator("article.upcoming-show");
  await expect(resultCards).toHaveCount(3);
  await expect(resultCards.nth(0)).toContainText("Schaumburg Public Library");
  await expect(resultCards.nth(0)).toContainText("January 30-31, 2027");
  await expect(
    resultCards.nth(0).locator(".upcoming-show__details > .upcoming-show__distance"),
  ).toContainText("3.5 miles away");
  await expect(resultCards.nth(0).locator(".upcoming-show__heading h3 a")).toHaveAttribute(
    "href",
    "/shows/2027-01-schaumburg/",
  );
  await expect(resultCards.nth(1)).toContainText("Member show");
  await expect(resultCards.nth(1).locator(".upcoming-show__access")).toContainText(
    "Open only to host members with timed tickets.",
  );
  await expect(resultCards.nth(1).locator(".show-venue__map")).toBeVisible();
  await expect(resultCards.nth(1).locator(".upcoming-show__calendar")).toBeVisible();
  await expect(resultCards.nth(2)).toContainText("Arlington Heights Memorial Library");
  await expect(
    resultCards.nth(2).locator(".upcoming-show__details > .upcoming-show__distance"),
  ).toContainText("6.9 miles away");
  await expect(resultCards.nth(2).locator(".upcoming-show__heading h3 a")).toHaveAttribute(
    "href",
    "/shows/2027-02-arlington-heights/",
  );
  expect(new URL(page.url()).search).toBe("");
  expect(indexRequests).toBe(1);

  await page.getByRole("button", { name: "Clear search" }).click();
  await expect(status).toBeEmpty();
  await expect(results).toBeHidden();
  await expect(grid).toBeEmpty();
  await expect(input).toHaveValue("");
  await expect(input).toBeFocused();

  await input.fill("99999");
  await page.getByRole("button", { name: "Find shows" }).click();
  await expect(status).toHaveText("ZIP code 99999 is not in the local location data.");
  await expect(results).toBeHidden();
  await expect(grid).toBeEmpty();
  expect(indexRequests).toBe(1);

  await input.fill("22222");
  await page.getByRole("button", { name: "Find shows" }).click();
  await expect(status).toContainText("No mapped shows are within 10 miles of 22222.");
  await expect(results).toBeHidden();
  await expect(grid).toBeEmpty();
  expect(indexRequests).toBe(1);

  await page.unroute("**/fixtures/zip-centroids.csv");
  await page.route("**/fixtures/zip-centroids.csv", (route) => route.fulfill({ status: 503 }));
  await loadNearbyFixture(page);
  await page.getByLabel("U.S. ZIP code").fill("11111");
  await page.getByRole("button", { name: "Find shows" }).click();
  await expect(page.getByRole("status")).toHaveText(
    "Nearby search is unavailable right now. Please try again.",
  );
  await expect(page.locator("[data-nearby-shows-results]")).toBeHidden();
  await expect(page.locator("[data-nearby-shows-grid]")).toBeEmpty();
  expect(new URL(page.url()).search).toBe("");
});

test("the library map leads to a branch, directions, and its show", async ({ browser, page }) => {
  await page.goto("/shows/library-map/");
  const marker = page.locator('.library-map__marker[href*="#library-venue-"]').first();
  const branchUrl = new URL((await marker.getAttribute("href"))!, page.url());
  const pinList = page.locator(".library-map__pin-list");
  await expect(page.locator(".library-map__legend-note")).toContainText("Pale color");
  const routeShields = await page.locator(".library-map__road-shield > title").allTextContents();
  expect(routeShields).toEqual(expect.arrayContaining(["I-290", "I-355", "IL-53"]));
  await expect(page.locator(".library-map__district--host").first()).toBeVisible();
  await pinList.locator("summary").click();
  const markerDestinations = await page
    .locator(".library-map__marker")
    .evaluateAll((markers) => markers.map((marker) => marker.getAttribute("href")));
  const pinListDestinations = await pinList
    .locator("a")
    .evaluateAll((links) => links.map((link) => link.getAttribute("href")));
  const compareDestinations = (left: string | null, right: string | null): number =>
    (left ?? "").localeCompare(right ?? "");
  expect([...pinListDestinations].sort(compareDestinations)).toEqual(
    [...markerDestinations].sort(compareDestinations),
  );
  for (const link of await pinList.locator("a").all()) {
    const box = await link.boundingBox();
    expect(box?.height).toBeGreaterThanOrEqual(44);
  }
  await pinList.locator("summary").click();
  const regionalLegend = page.getByRole("list", { name: "Library show regions" });
  await expect(regionalLegend).toContainText("Northwest Suburbs");
  await expect(regionalLegend).toContainText("Near West Suburbs");
  await expect(regionalLegend).toContainText("Far West Suburbs");
  const nearWestTint = page.locator('.library-map__region-tint[data-region="Near West Suburbs"]');
  const farWestTint = page.locator('.library-map__region-tint[data-region="Far West Suburbs"]');
  await expect(nearWestTint.first()).toBeVisible();
  await expect(farWestTint.first()).toBeVisible();
  expect(await nearWestTint.first().evaluate((path) => getComputedStyle(path).fill)).not.toBe(
    await farWestTint.first().evaluate((path) => getComputedStyle(path).fill),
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

  await page.getByRole("link", { name: "Open the library show directory" }).focus();
  await page.keyboard.press("Tab");
  await expect(marker).toBeFocused();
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
  await expect(noJavaScriptPage.locator(".upcoming-show").first()).toBeVisible();
  await expect(noJavaScriptPage.locator("[data-nearby-shows]")).toBeHidden();
  await noJavaScriptPage.goto("/shows/nearby/");
  await expect(noJavaScriptPage.locator("article.upcoming-show")).toHaveCount(0);
  await expect(noJavaScriptPage.locator("[data-nearby-shows]")).toBeHidden();
  await expect(
    noJavaScriptPage.getByRole("link", { name: "Browse all upcoming shows" }),
  ).toHaveAttribute("href", "../");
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
  const detailPin = venue.locator(".show-venue__pin:not(.show-venue__pin--approximate)");
  await expect(detailPin).toBeVisible();
  await expect(detailPin).toHaveAttribute("r", "13");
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

test("show pages keep compact chronological navigation in a fixed, repeatable row", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/shows/2022-10-elk_grove_village/");

  const sequences = page.getByRole("navigation", { name: "Show navigation" });
  await expect(sequences).toHaveCount(2);
  const topSequence = page.locator('nav.show-sequence--top[aria-label="Show navigation"]');
  const bottomSequence = page.locator('nav.show-sequence--bottom[aria-label="Show navigation"]');
  await expect(topSequence).toHaveCount(1);
  await expect(bottomSequence).toHaveCount(1);

  const steps = ["previous_at_venue", "previous", "archive", "next", "next_at_venue"];
  for (const sequence of [topSequence, bottomSequence]) {
    await expect(sequence.locator(".show-sequence__control")).toHaveCount(steps.length);
    await expect(sequence.locator(".show-sequence__tooltip")).toHaveCount(steps.length);
    for (const step of steps) {
      await expect(sequence.locator(`[data-show-step="${step}"]`)).toHaveCount(1);
      await expect(
        sequence.locator(
          `.show-sequence__item:has([data-show-step="${step}"]) .show-sequence__tooltip`,
        ),
      ).toHaveCount(1);
    }
  }
  const [topContract, bottomContract] = await sequences.evaluateAll((rows) =>
    rows.map((row) =>
      Array.from(row.querySelectorAll(".show-sequence__control"), (control) => ({
        step: control.getAttribute("data-show-step"),
        href: control.getAttribute("href"),
        label: control.getAttribute("aria-label"),
        name: control.querySelector(".show-sequence__name")?.textContent?.trim(),
        date: control.querySelector(".show-sequence__full-date")?.textContent?.trim(),
        disabled: control instanceof HTMLButtonElement && control.disabled,
      })),
    ),
  );
  expect(topContract?.map((control) => control.step)).toEqual(steps);
  expect(bottomContract).toEqual(topContract);

  const expectedLinks = [
    [
      "previous_at_venue",
      "/shows/2017-10-elk_grove_village/",
      "Previous at this venue: Elk Grove Village October 2017",
    ],
    ["previous", "/shows/2022-09-cary/", "Previous show: Cary September 2022"],
    ["archive", "/shows/past-shows/", "Browse all past shows"],
    ["next", "/shows/2022-12-cantigny/", "Next show: Cantigny December 2022"],
    [
      "next_at_venue",
      "/shows/2027-05-elk_grove_village/",
      "Next at this venue: Elk Grove Village May 2027",
    ],
  ] as const;
  for (const [step, expectedPath, expectedLabel] of expectedLinks) {
    const control = topSequence.locator(`[data-show-step="${step}"]`);
    await expect(control).toHaveAccessibleName(expectedLabel);
    const href = await control.getAttribute("href");
    expect(href).not.toBeNull();
    expect(new URL(href!, page.url()).pathname).toBe(expectedPath);
  }
  await expect(topSequence.locator('[data-show-step="previous"] .show-sequence__name')).toHaveText(
    "Cary",
  );
  await expect(
    topSequence.locator('[data-show-step="previous"] .show-sequence__full-date'),
  ).toBeVisible();
  await expect(topSequence.locator('[data-show-step="previous"] time')).toHaveAttribute(
    "datetime",
    "2022-09",
  );

  const breadcrumb = page.getByRole("navigation", { name: "Breadcrumbs" });
  const title = page.getByRole("heading", { level: 1 });
  const [breadcrumbBox, topBox, titleBox] = await Promise.all([
    breadcrumb.boundingBox(),
    topSequence.boundingBox(),
    title.boundingBox(),
  ]);
  expect(breadcrumbBox).not.toBeNull();
  expect(topBox).not.toBeNull();
  expect(titleBox).not.toBeNull();
  expect(topBox!.y).toBeGreaterThanOrEqual(breadcrumbBox!.y + breadcrumbBox!.height - 1);
  expect(titleBox!.y).toBeGreaterThanOrEqual(topBox!.y + topBox!.height - 1);

  const tooltip = topSequence.locator(
    '.show-sequence__item:has([data-show-step="previous"]) .show-sequence__tooltip',
  );
  await expect(tooltip).toBeHidden();
  await topSequence.locator('[data-show-step="previous"]').hover();
  await expect(tooltip).toBeVisible();
  await expect(tooltip).toHaveText("Previous show: Cary, September 2022");
  await page.keyboard.press("Escape");
  await expect(tooltip).toBeHidden();
  const previousControl = topSequence.locator('[data-show-step="previous"]');
  await previousControl.focus();
  await expect(tooltip).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(tooltip).toBeHidden();
  await expect(previousControl).toBeFocused();

  await page.goto("/shows/2028-11-tinley_park/");
  const endpointSequence = page.locator('nav.show-sequence--top[aria-label="Show navigation"]');
  for (const step of ["next", "next_at_venue"]) {
    const control = endpointSequence.locator(`[data-show-step="${step}"]`);
    await expect(control).toHaveJSProperty("tagName", "BUTTON");
    await expect(control).toBeDisabled();
  }

  await page.goto("/shows/2022-09-cary/");
  const firstNext = page
    .locator('nav.show-sequence--top[aria-label="Show navigation"]')
    .locator('[data-show-step="next"]');
  const firstNextBox = await firstNext.boundingBox();
  expect(firstNextBox).not.toBeNull();
  await page.mouse.click(
    firstNextBox!.x + firstNextBox!.width / 2,
    firstNextBox!.y + firstNextBox!.height / 2,
  );
  await expect(page).toHaveURL(/\/shows\/2022-10-elk_grove_village\/$/);

  const repeatedNext = page
    .locator('nav.show-sequence--top[aria-label="Show navigation"]')
    .locator('[data-show-step="next"]');
  const repeatedNextBox = await repeatedNext.boundingBox();
  expect(repeatedNextBox).not.toBeNull();
  expect(Math.abs(repeatedNextBox!.x - firstNextBox!.x)).toBeLessThan(1);
  expect(Math.abs(repeatedNextBox!.y - firstNextBox!.y)).toBeLessThan(1);
  await page.mouse.click(
    firstNextBox!.x + firstNextBox!.width / 2,
    firstNextBox!.y + firstNextBox!.height / 2,
  );
  await expect(page).toHaveURL(/\/shows\/2022-12-cantigny\/$/);

  await page.setViewportSize({ width: 390, height: 844 });
  const mobileSequence = page.locator('nav.show-sequence--top[aria-label="Show navigation"]');
  const mobileBoxes = await mobileSequence
    .locator(".show-sequence__control")
    .evaluateAll((controls) => controls.map((control) => control.getBoundingClientRect().toJSON()));
  expect(mobileBoxes).toHaveLength(steps.length);
  for (const [index, box] of mobileBoxes.entries()) {
    if (index === steps.indexOf("archive")) {
      expect(box.width).toBeLessThan(mobileBoxes[0].width);
    } else {
      expect(Math.abs(box.width - mobileBoxes[0].width)).toBeLessThan(1);
    }
    expect(Math.abs(box.height - mobileBoxes[0].height)).toBeLessThan(1);
    expect(Math.abs(box.y - mobileBoxes[0].y)).toBeLessThan(1);
  }
  const mobilePrevious = mobileSequence.locator('[data-show-step="previous"]');
  await expect(mobilePrevious.locator(".show-sequence__name")).toBeVisible();
  await expect(mobilePrevious.locator(".show-sequence__short-date")).toBeVisible();
  await page.setViewportSize({ width: 320, height: 844 });
  await expect(mobilePrevious.locator(".show-sequence__brief-date")).toBeVisible();
  await expect(mobilePrevious).toHaveAccessibleName("Previous show: Elk Grove Village Oct '22");
  const visibleDatesFit = await mobileSequence
    .locator(".show-sequence__date")
    .evaluateAll((dates) => dates.every((date) => date.scrollWidth <= date.clientWidth + 1));
  expect(visibleDatesFit).toBe(true);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
});
