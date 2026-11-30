import { expect, test } from "@playwright/test";

test("show video posters keep their fallback link and load YouTube on request", async ({
  browser,
  page,
}) => {
  const noJavaScript = await browser.newContext({ javaScriptEnabled: false });
  const fallbackPage = await noJavaScript.newPage();
  await fallbackPage.goto("/shows/2016-10-addison/");
  await expect(
    fallbackPage.getByRole("link", { name: "Watch the display video", exact: true }),
  ).toHaveAttribute("href", /watch\?v=w-GW41H4CZU/);
  await noJavaScript.close();

  let playerRequests = 0;
  await page.route("https://www.youtube-nocookie.com/embed/**", async (route) => {
    playerRequests += 1;
    await route.fulfill({ contentType: "text/html", body: "<title>Video player</title>" });
  });
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/shows/2016-10-addison/");

  const watch = page.getByRole("button", { name: "Watch the display video" });
  await expect(watch).toBeVisible();
  expect(playerRequests).toBe(0);

  const playerRequest = page.waitForRequest(
    "https://www.youtube-nocookie.com/embed/w-GW41H4CZU?autoplay=1",
  );
  await watch.press("Enter");
  await playerRequest;
  const player = page.locator("iframe.show-video-player");
  await expect(player).toHaveAttribute("title", /Watch the display video/);
  await expect(player).toHaveAttribute(
    "src",
    /youtube-nocookie\.com\/embed\/w-GW41H4CZU\?autoplay=1/,
  );
  await expect(player).toBeFocused();
  expect(await player.evaluate((frame) => frame.clientHeight)).toBeGreaterThanOrEqual(200);
  expect(playerRequests).toBe(1);
});
