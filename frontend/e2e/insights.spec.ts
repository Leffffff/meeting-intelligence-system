import { expect, test } from "@playwright/test";

import { mockApi } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
  await page.goto("/insights");
});

test("insights page shows decisions, action items, and key topics", async ({ page }) => {
  await expect(page.getByRole("heading", { name: "Insights", level: 1 })).toBeVisible();

  // Section headers carry a count (e.g. "Decisions(2)") + their unique content.
  await expect(page.getByText(/^Decisions\(\d+\)$/)).toBeVisible();
  await expect(
    page.getByText("The analytics dashboard is being pushed to the next sprint to focus on checkout."),
  ).toBeVisible();

  await expect(page.getByText(/^Action Items\(\d+\)$/)).toBeVisible();
  await expect(page.getByText("Wire up new error states for the checkout refactor")).toBeVisible();

  await expect(page.getByText(/^Key Topics\(\d+\)$/)).toBeVisible();
  await expect(page.getByText("Checkout refactor progress")).toBeVisible();
});
