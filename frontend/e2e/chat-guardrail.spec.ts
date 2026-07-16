import { expect, test } from "@playwright/test";

import { mockApi, OFF_TOPIC_QUESTION } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
  await page.goto("/chat");
});

test("off-topic question returns 'not discussed' with no citations", async ({ page }) => {
  await page.getByRole("textbox").fill(OFF_TOPIC_QUESTION);
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText(/not discussed/i)).toBeVisible();
  await expect(page.getByRole("button", { name: /@ 00:/ })).toHaveCount(0);
});
