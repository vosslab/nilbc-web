/// <reference types="node" />
import { expect, test } from "@playwright/test";

test.use({ javaScriptEnabled: false, reducedMotion: "reduce" });

test.describe("dragging bricks", () => {
  test.use({ javaScriptEnabled: true });

  test("dragging selects both tabletop edges and cancels outside the table", async ({ page }) => {
    await page.goto("/builds/brick-table/");
    const pile = page.locator(".pile");
    const tabletop = (await page.locator(".tabletop").boundingBox())!;
    const count = page.locator(".remaining");
    await pile.hover();
    await page.mouse.down();
    await page.mouse.move(tabletop.x + 10, tabletop.y + 50);
    await expect(page.locator(".held")).toBeVisible();
    await expect(page.locator(".landing .brick:visible")).toHaveCount(0);
    await page.mouse.up();
    await expect(count).toHaveText("Bricks left 19", { useInnerText: true });
    await page.getByRole("checkbox", { name: "Undo" }).click();
    await expect(page.getByRole("radio", { name: "1", exact: true })).toBeChecked();
    await expect(count).toHaveText("Bricks left 20", { useInnerText: true });
    await pile.hover();
    await page.mouse.down();
    await page.mouse.move(tabletop.x + tabletop.width - 10, tabletop.y + 50);
    await page.mouse.up();
    await expect(count).toHaveText("Bricks left 19", { useInnerText: true });
    await page.getByRole("checkbox", { name: "Undo" }).click();
    await expect(page.getByRole("radio", { name: "21", exact: true })).toBeChecked();
    await pile.hover();
    await page.mouse.down();
    await page.mouse.move(tabletop.x + tabletop.width / 2, tabletop.y + 50);
    await page.mouse.move(0, 0);
    await page.mouse.up();
    await expect(page.getByRole("radio", { name: "21", exact: true })).toBeChecked();
    await expect(count).toHaveText("Bricks left 20", { useInnerText: true });
  });

  test("a stacked brick can move and undo returns it to its support", async ({ page }) => {
    await page.goto("/builds/brick-table/");
    const table = page.getByRole("form", { name: "Brick table" });
    const aim = async (): Promise<void> => {
      await table.getByRole("radio", { name: "11", exact: true }).check();
    };
    const place = table.getByRole("checkbox", { name: "Place brick" });
    const bricks = table.locator(".landing .brick:visible");
    const count = table.getByRole("status");

    await aim();
    await place.click();
    await aim();
    await place.click();
    await expect(bricks).toHaveCount(2);
    const bottom = (await bricks.first().boundingBox())!;
    const top = (await bricks.last().boundingBox())!;
    expect(bottom.x).toBeCloseTo(top.x, 0);
    expect(top.y).toBeCloseTo(bottom.y - bottom.height, 0);

    await page.mouse.move(bottom.x + bottom.width / 2, bottom.y + bottom.height / 2);
    await page.mouse.down();
    await page.mouse.move(0, 0);
    await page.mouse.up();
    await expect(bricks).toHaveCount(2);
    await expect(count).toHaveText("Bricks left 18", { useInnerText: true });
    expect((await bricks.first().boundingBox())!.x).toBeCloseTo(bottom.x, 0);
    expect((await bricks.last().boundingBox())!.y).toBeCloseTo(top.y, 0);

    // Playwright may scroll to the placement controls while building the stack.
    const tabletop = (await table.locator(".tabletop").boundingBox())!;
    await page.mouse.move(bottom.x + bottom.width / 2, bottom.y + bottom.height / 2);
    await page.mouse.down();
    await page.mouse.move(tabletop.x + tabletop.width - 10, tabletop.y + tabletop.height / 2);
    await expect(page.locator(".held")).toBeVisible();
    await expect(bricks).toHaveCount(1);
    await expect(count).toHaveText("Bricks left 18", { useInnerText: true });
    const settledTop = (await bricks.boundingBox())!;
    expect(settledTop.y).toBeCloseTo(bottom.y, 0);
    await page.mouse.up();
    await expect(bricks).toHaveCount(2);
    const moved = (await bricks.last().boundingBox())!;
    expect(moved.y).toBeCloseTo(settledTop.y, 0);
    await expect(count).toHaveText("Bricks left 18", { useInnerText: true });
    expect(moved.x).toBeGreaterThan(tabletop.x + tabletop.width * 0.6);

    await table.getByRole("checkbox", { name: "Undo" }).click();
    await expect(bricks).toHaveCount(2);
    const restoredBottom = (await bricks.first().boundingBox())!;
    const restoredTop = (await bricks.last().boundingBox())!;
    expect(restoredBottom.x).toBeCloseTo(bottom.x, 0);
    expect(restoredTop.x).toBeCloseTo(top.x, 0);
    expect(restoredTop.y).toBeCloseTo(top.y, 0);
  });
});

test.describe("compact move controls", () => {
  test.use({ javaScriptEnabled: true });

  test("stacked bricks can move without dragging", async ({ page }) => {
    await page.goto("/builds/brick-table/");
    const table = page.getByRole("form", { name: "Brick table" });
    const place = table.getByRole("checkbox", { name: "Place brick" });

    await table.getByRole("radio", { name: "11", exact: true }).check();
    await place.click();
    await table.getByRole("radio", { name: "11", exact: true }).check();
    await place.click();

    const move = table.locator("summary").filter({ hasText: "Move a stacked brick" });
    await expect(move).toBeVisible();
    await move.click();
    const source = table.locator("[data-move-brick]");
    expect(
      await source
        .locator("option:not(:disabled)")
        .evaluateAll((options) => options.map((option) => option.getAttribute("value"))),
    ).toEqual(["1", "2"]);
    await source.selectOption("1");
    await table.locator("[data-move-position]").selectOption("21");
    await table.getByRole("button", { name: "Move brick" }).click();
    expect(
      await source
        .locator("option:not(:disabled)")
        .evaluateAll((options) => options.map((option) => option.getAttribute("value"))),
    ).toEqual(["1", "2"]);
    await expect(table.locator("#aim-1-11")).toBeChecked();
    await expect(table.locator("#aim-2-21")).toBeChecked();
    await expect(table.locator("[data-move-status]")).toHaveText(
      "Moved the selected brick from position 11 to position 21.",
    );

    await table.getByRole("checkbox", { name: "Undo" }).click();
    await expect(table.locator("#aim-1-11")).toBeChecked();
    await expect(table.locator("#aim-2-11")).toBeChecked();
  });
});

test("the brick table supports six- and two-stud overlaps", async ({ page }) => {
  await page.goto("/builds/");
  await page.getByRole("link", { name: /build me a tower at the brick table/i }).click();
  const table = page.getByRole("form", { name: "Brick table" });
  const aim = async (position: number): Promise<void> => {
    await table.getByRole("radio", { name: String(position), exact: true }).check();
  };
  const place = table.getByRole("checkbox", { name: "Place brick" });
  const undo = table.getByRole("checkbox", { name: "Undo" });
  const bricks = table.locator(".landing .brick:visible");
  await aim(11);
  await place.click();
  const first = (await bricks.first().boundingBox())!;
  await aim(12);
  await place.click();
  const sixStud = (await bricks.last().boundingBox())!;
  expect(sixStud.x).toBeCloseTo(first.x + first.width / 4, 0);
  expect(sixStud.y).toBeCloseTo(first.y - first.height, 0);
  await undo.click();
  await aim(14);
  await place.click();
  const twoStud = (await bricks.last().boundingBox())!;
  expect(twoStud.x).toBeCloseTo(first.x + (3 * first.width) / 4, 0);
  expect(twoStud.y).toBeCloseTo(first.y - first.height, 0);
  await undo.click();
  await aim(15);
  await place.click();
  const edgeToEdge = (await bricks.last().boundingBox())!;
  expect(edgeToEdge.x).toBeCloseTo(first.x + first.width, 0);
  expect(edgeToEdge.y).toBeCloseTo(first.y, 0);
  await expect(table.locator(".loose .brick:visible")).toHaveCount(18);
  await expect(table.getByRole("status")).toHaveText("Bricks left 18", { useInnerText: true });
});

test("keyboard controls advance one turn and allow undo", async ({ page, browserName }) => {
  await page.goto("/builds/brick-table/");
  // macOS WebKit uses Option+Tab to include native form controls.
  const tab = browserName === "webkit" && process.platform === "darwin" ? "Alt+Tab" : "Tab";
  const radio = page.getByRole("radio", { name: "11", exact: true });
  await expect(radio).toHaveCount(1);
  await radio.focus();
  await page.keyboard.press("ArrowLeft");
  await expect(page.getByRole("radio", { name: "10", exact: true })).toBeChecked();
  await page.keyboard.press(tab);
  await expect(page.getByRole("checkbox", { name: "Place brick" })).toBeFocused();
  await page.keyboard.press("Space");
  await expect(page.getByRole("checkbox", { name: "Undo" })).toBeFocused();
  await page.keyboard.press(tab);
  await expect(radio).toBeFocused();
  await page.keyboard.press(`Shift+${tab}`);
  await page.keyboard.press("Space");
  await expect(page.getByRole("group", { name: "Position for brick 1 of 20" })).toBeVisible();
});

test("a full tower fits the table and can be reopened or reset on a phone", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 720 });
  await page.goto("/builds/brick-table/");
  const table = page.getByRole("form", { name: "Brick table" });
  const place = table.getByRole("checkbox", { name: "Place brick" });
  const bricks = table.locator(".landing .brick:visible");
  await expect(place).toHaveCount(1);
  for (let turn = 0; turn < 20; turn++) {
    await place.click();
  }
  await expect(place).toHaveCount(0);
  await expect(table.getByText("All 20 bricks placed!")).toBeVisible();
  await expect(table.getByRole("status")).toHaveText("Bricks left 0", { useInnerText: true });
  await expect(bricks).toHaveCount(20);
  const first = (await bricks.first().boundingBox())!;
  const last = (await bricks.last().boundingBox())!;
  const tabletop = (await table.locator(".tabletop").boundingBox())!;
  expect(last.y).toBeCloseTo(first.y - 19 * first.height, 0);
  expect(last.y).toBeGreaterThanOrEqual(tabletop.y);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
  await table.getByRole("checkbox", { name: "Undo" }).click();
  await expect(place).toBeVisible();
  await table.getByRole("button", { name: "Start over" }).click();
  await expect(table.locator(".loose .brick:visible")).toHaveCount(20);
  await expect(bricks).toHaveCount(0);
  await expect(table.getByRole("status")).toHaveText("Bricks left 20", { useInnerText: true });
});
