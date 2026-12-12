import { expect, test } from "@playwright/test";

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
