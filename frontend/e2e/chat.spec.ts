import { expect, test } from "@playwright/test";

import { mockApi } from "./fixtures/api";

test.beforeEach(async ({ page }) => {
  await mockApi(page);
  await page.goto("/chat");
});

test("chat returns an answer with inline citations", async ({ page }) => {
  await page.getByRole("textbox").fill("What action items came out of the incident retro?");
  await page.getByRole("button", { name: "Send" }).click();

  // Match a phrase unique to the answer — the question is echoed in its own bubble
  // and shares wording, so an ambiguous matcher would hit both.
  await expect(page.getByText(/Two action items came out of the incident retro/)).toBeVisible();
  await expect(page.getByRole("button", { name: /incident retro @ 00:01:22/ })).toBeVisible();
  await expect(page.getByRole("button", { name: /incident retro @ 00:01:41/ })).toBeVisible();
});

test("clicking a citation opens the transcript panel with the cited turn", async ({ page }) => {
  await page.getByRole("textbox").fill("What action items came out of the incident retro?");
  await page.getByRole("button", { name: "Send" }).click();

  await page.getByRole("button", { name: /incident retro @ 00:01:22/ }).click();

  const panel = page.getByRole("dialog");
  await expect(panel).toBeVisible();
  await expect(panel.getByText("Cited at")).toBeVisible();
  await expect(
    panel.getByText("I'll update the deploy pipeline to enforce two approvals"),
  ).toBeVisible();

  await panel.getByRole("button", { name: "Close" }).click();
  await expect(panel).not.toBeVisible();
});
