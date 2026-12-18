const assert = require("node:assert/strict");
const { mkdtemp, rm } = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require(process.env.WIREFRAME_PLAYWRIGHT || "playwright");

async function main() {
  const files = process.argv.slice(2);
  if (!files.length) throw new Error("장비 대여 예제 HTML 경로를 지정하세요.");
  const folder = await mkdtemp(path.join(os.tmpdir(), "wireframe-test-"));
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.WIREFRAME_BROWSER || undefined });
    const page = await browser.newPage({ acceptDownloads: true, viewport: { width: 1280, height: 720 } });
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    const open = file => page.goto(pathToFileURL(path.resolve(file)).href);
    const comment = page.locator("#comment");
    const role = name => page.getByRole("button", { name });
    const userText = "\n한글 · 🙂 · </script> & <b>검토</b> $&";

    async function save(name) {
      await page.locator("#save-as").click();
      await page.locator("#filename").fill(name);
      const [download] = await Promise.all([
        page.waitForEvent("download"),
        page.locator("#save-form button[type=submit]").click()
      ]);
      assert.equal(download.suggestedFilename(), name + ".html");
      const file = path.join(folder, download.suggestedFilename());
      await download.saveAs(file);
      return file;
    }

    await open(files[0]);
    await role("사용자 화면").waitFor();
    assert.equal(await role("관리 이력").count(), 0);
    await page.locator("#description-list tr").first().hover();
    assert.equal(await page.locator('[data-block=stock].highlighted').count(), 1);
    const reviewToggle = page.locator("#review-toggle");
    await reviewToggle.click();
    assert.equal(await page.locator("#review").isVisible(), false);
    await reviewToggle.click();
    await comment.fill(userText);
    await role("대여 요청").click();
    await page.locator("#modal-comment").fill("모달 의견");
    await page.getByLabel("사용 목적").fill("사내 교육");
    await page.locator("#close-dialog").click();
    await role("관리자 화면").click();
    assert.equal(await comment.inputValue(), "");
    await comment.fill("관리자 의견");
    await role("행 추가").click();
    await page.getByLabel("3행 장비명").fill("추가 마이크");
    await role("관리 이력").click();
    await comment.fill("별도 메뉴 의견");
    await role("장비 목록").click();
    assert.equal(await comment.inputValue(), "관리자 의견");
    await open(await save("검토본 1"));
    assert.equal(await comment.inputValue(), "관리자 의견");
    assert.equal(await page.getByLabel("3행 장비명").inputValue(), "추가 마이크");
    await role("사용자 화면").click();
    assert.equal(await comment.inputValue(), userText);
    assert.equal(await page.getByText("추가 마이크", { exact: true }).count(), 1);
    await role("대여 요청").click();
    assert.equal(await page.locator("#modal-comment").inputValue(), "모달 의견");
    assert.equal(await page.getByLabel("사용 목적").inputValue(), "사내 교육");
    await page.locator("#close-dialog").click();
    await reviewToggle.click();
    await open(await save("검토본 2"));
    assert.equal(await page.locator("#review").isVisible(), false);
    await reviewToggle.click();
    assert.equal(await comment.inputValue(), userText);
    await role("관리자 화면").click();
    await role("관리 이력").click();
    assert.equal(await comment.inputValue(), "별도 메뉴 의견");
    await page.setViewportSize({ width: 390, height: 760 });
    const toggle = page.locator("#menu-toggle");
    if (await toggle.getAttribute("aria-expanded") === "true") await toggle.click();
    await toggle.click();
    await role("장비 목록").click();
    assert.equal(await toggle.getAttribute("aria-expanded"), "false");
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);

    if (files[1]) {
      await open(files[1]);
      await comment.waitFor();
      assert.equal(await page.locator("#role-switch").isVisible(), false);
      await comment.fill("역할 없는 화면 의견");
      await open(await save("공용 검토본"));
      assert.equal(await comment.inputValue(), "역할 없는 화면 의견");
    }
    assert.deepEqual(errors, []);
    console.log("브라우저 검증 통과 — 메뉴·권한·모달·편집·Comment·저장 파일 재열기·재저장");
  } finally {
    try {
      await browser?.close();
    } finally {
      await rm(folder, { recursive: true, force: true });
    }
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
