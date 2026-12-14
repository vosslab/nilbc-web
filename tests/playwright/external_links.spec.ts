import { expect, test } from "@playwright/test";

test.use({ javaScriptEnabled: false });

test("links that leave the site have a visible icon and accessible description", async ({
  page,
}) => {
  await page.goto("/news/");

  const story = page.getByRole("link", {
    name: "Open the original: Building creativity with Legos",
    exact: true,
  });
  await expect(story).toHaveAccessibleDescription("External site");
  expect(await story.evaluate((link) => getComputedStyle(link, "::after").maskImage)).toContain(
    "external-link.svg",
  );

  const footer = page.getByRole("contentinfo");
  await expect(footer.getByRole("link", { name: "Instagram" })).toHaveAccessibleDescription(
    "External site",
  );
  await expect(footer.getByRole("link", { name: "niltc.contact@gmail.com" })).not.toHaveAttribute(
    "data-external-link",
  );
  await expect(
    footer.getByRole("link", { name: "Northern Illinois Brick Club" }),
  ).not.toHaveAttribute("data-external-link");

  await page.goto("/shows/2016-10-addison/");
  await expect(
    page.getByRole("link", { name: "Watch the display video" }),
  ).toHaveAccessibleDescription("External site");
});

test("press cards provide sourced club-record context and link to their shows", async ({
  page,
}) => {
  await page.goto("/news/");

  const card = page.locator(".press-card").filter({
    has: page.getByRole("heading", { name: "For LEGO fans, show in St. Charles hits the spot" }),
  });
  await expect(card).toContainText("St. Charles Public Library");
  await expect(card).toContainText("March 22 - 23, 2025");

  const show = card.getByRole("link", { name: /Explore St\. Charles Public Library/ });
  await expect(show).not.toHaveAttribute("data-external-link");
  await show.click();
  await expect(page).toHaveURL(/\/shows\/2025-03-st_charles\/$/);
});
