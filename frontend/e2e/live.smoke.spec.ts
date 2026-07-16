import { expect, test } from "@playwright/test";

// @live — runs against the real docker stack (real Voyage + Claude). Assertions
// stay loose so non-deterministic LLM output never makes the suite flaky.
// Requires `docker compose up` with real keys, then: npm run test:e2e:live

test("meetings page shows at least one real meeting", async ({ page }) => {
  await page.goto("/meetings");
  await expect(page.getByRole("heading", { name: "Meetings", level: 1 })).toBeVisible();
  await expect(page.locator("h3").first()).toBeVisible();
});

test("real chat returns a grounded answer with a citation", async ({ page }) => {
  await page.goto("/chat");
  await page.getByRole("textbox").fill("What action items came out of the incident retro?");
  await page.getByRole("button", { name: "Send" }).click();

  // A citation button appears once the grounded answer comes back.
  await expect(page.getByRole("button", { name: /@ 00:/ }).first()).toBeVisible({
    timeout: 30_000,
  });
});

test("real chat refuses an off-topic question", async ({ page }) => {
  await page.goto("/chat");
  await page.getByRole("textbox").fill("What is the company's vacation policy?");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText(/not discussed/i)).toBeVisible({ timeout: 30_000 });
});
