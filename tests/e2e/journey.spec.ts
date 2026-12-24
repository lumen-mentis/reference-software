import { expect, test } from "@playwright/test";

const password = "Synthetic-Pass-123";

test("register, login, chat with context, history, reload, logout, re-login", async ({ page }) => {
  const username = `e2e_${Date.now()}`;

  await page.goto("/");
  await expect(page).toHaveURL(/\/login$/);
  await page.getByRole("link", { name: /회원가입/ }).click();
  await page.getByLabel("아이디").fill(username);
  await page.getByLabel("비밀번호").fill(password);
  await page.getByRole("button", { name: "가입하기" }).click();
  await expect(page).toHaveURL(/\/login/);
  await expect(page.getByText("가입이 완료되었습니다")).toBeVisible();

  await page.getByLabel("아이디").fill(username);
  await page.getByLabel("비밀번호").fill(password);
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page).toHaveURL(/\/chat$/);
  await expect(page.getByText("General Assistant").first()).toBeVisible();

  const composer = page.getByLabel("질문", { exact: true });
  await composer.fill("What is FastAPI?");
  await page.getByRole("button", { name: "전송" }).click();
  await expect(page.getByText("[fake answer] What is FastAPI? (context pairs: 0)").first()).toBeVisible();
  await expect(composer).toHaveValue("");

  await composer.fill("What did I just ask?");
  await composer.press("Enter");
  await expect(page.getByText("(context pairs: 1)").first()).toBeVisible();

  // Untrusted answer text is rendered as text, never as markup.
  await composer.fill("<img src=x onerror=\"window.__xss=1\">");
  await page.getByRole("button", { name: "전송" }).click();
  await expect(page.getByText("<img src=x onerror=\"window.__xss=1\">").first()).toBeVisible();
  expect(await page.locator("img[src=x]").count()).toBe(0);
  expect(await page.evaluate(() => (window as unknown as { __xss?: number }).__xss)).toBeUndefined();

  // Session cookie is HttpOnly: not readable by page scripts.
  expect(await page.evaluate(() => document.cookie)).not.toContain("session_id");

  // Refresh keeps the session (GET /api/auth/me) and reloads history.
  await page.reload();
  await expect(page).toHaveURL(/\/chat$/);
  await expect(page.getByText("[fake answer] What is FastAPI? (context pairs: 0)").first()).toBeVisible();

  await page.getByRole("button", { name: "로그아웃" }).click();
  await expect(page).toHaveURL(/\/login/);
  await page.goto("/chat");
  await expect(page).toHaveURL(/\/login/);

  await page.getByLabel("아이디").fill(username);
  await page.getByLabel("비밀번호").fill(password);
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page.getByText("[fake answer] What did I just ask? (context pairs: 1)").first()).toBeVisible();
});

test("wrong password shows the uniform credentials error", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("아이디").fill("nobody_here");
  await page.getByLabel("비밀번호").fill("Wrong-Pass-123");
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page.getByText("아이디 또는 비밀번호가 올바르지 않습니다.")).toBeVisible();
  await expect(page).toHaveURL(/\/login/);
});
