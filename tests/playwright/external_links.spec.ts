import { expect, test } from "@playwright/test";

test.use({ javaScriptEnabled: false });

test("links that leave the site have a visible icon and accessible description", async ({
  page,
}) => {
  await page.goto("/news/");

  const story = page.getByRole("link", {
    name: "Building creativity with Legos",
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
