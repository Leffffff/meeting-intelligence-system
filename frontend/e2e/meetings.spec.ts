import { expect, test } from "@playwright/test";

import { mockApi } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
});

test("meetings page lists seeded meetings", async ({ page }) => {
  await page.goto("/meetings");

  await expect(page.getByRole("heading", { name: "Meetings", level: 1 })).toBeVisible();
  await expect(page.getByRole("heading", { name: "team standup" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "incident retro" })).toBeVisible();

  // participant chips + API-online badge
  await expect(page.getByText("Priya")).toBeVisible();
  await expect(page.getByText("online")).toBeVisible();
});
