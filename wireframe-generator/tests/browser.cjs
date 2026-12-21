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
    await reviewToggle.click();
    await role("대여 요청").click();
    assert.equal(await page.locator("#review").isVisible(), true);
    assert.equal(await page.locator("#view-dialog:modal").count(), 0);
    assert.equal(await page.locator("#view-dialog textarea#comment").count(), 0);
    assert.equal(await page.locator("#review #description-list").getByText("장비와 시작일을 입력합니다.", { exact: true }).count(), 1);
    const [dialogBounds, reviewBounds] = await Promise.all([
      page.locator("#view-dialog").boundingBox(), page.locator("#review").boundingBox()
    ]);
    assert.ok(dialogBounds.x + dialogBounds.width <= reviewBounds.x);
    await page.locator("#description-list tr").first().hover();
    assert.equal(await page.locator('[data-block=request-form].highlighted').count(), 1);
    await comment.fill("모달 의견");
    await page.getByLabel("사용 목적").fill("사내 교육");
    const modalSave = await save("팝업 검토본");
    const preview = await browser.newPage();
    try {
      await preview.goto(pathToFileURL(modalSave).href);
      await preview.getByRole("button", {name: "대여 요청", exact: true}).click();
      assert.equal(await preview.locator("#review #comment").inputValue(), "모달 의견");
    } finally {
      await preview.close();
    }
    await page.keyboard.press("Escape");
    assert.equal(await page.locator("#view-dialog").isVisible(), false);
    assert.equal(await page.locator("#review").isVisible(), false);
    await reviewToggle.click();
    assert.equal(await comment.inputValue(), userText);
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
    assert.equal(await comment.inputValue(), "모달 의견");
    assert.equal(await page.getByLabel("사용 목적").inputValue(), "사내 교육");
    await role("관리자 화면").click();
    assert.equal(await page.locator("#view-dialog").isVisible(), false);
    assert.equal(await comment.inputValue(), "관리자 의견");
    await role("사용자 화면").click();
    assert.equal(await comment.inputValue(), userText);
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
    if (files[2]) {
      await open(files[2]);
      assert.equal(await page.getByText("검토용 가상 데이터", {exact: true}).count(), 1);
      const pager = page.locator(".table-pages");
      const table = page.getByRole("table", {name: "업무 요청"});
      const align = element => getComputedStyle(element).textAlign;
      assert.equal(await page.locator(".table-count").count(), 0);
      assert.equal(await pager.locator("span").textContent(), "1/2페이지");
      assert.equal(await pager.evaluate(element => getComputedStyle(element).justifyContent), "center");
      assert.ok((await table.locator("th").evaluateAll(headers => headers.map(th => getComputedStyle(th).textAlign))).every(value => value === "center"));
      assert.equal(await table.locator("tbody tr").first().locator("td").nth(1).evaluate(align), "left");
      assert.equal(await table.locator("tbody tr").first().locator("td").nth(3).evaluate(align), "center");
      await role("다음 페이지").click();
      assert.equal(await pager.locator("span").textContent(), "2/2페이지");
      await page.getByText("교육 신청", {exact: true}).waitFor();
      await role("요청 번호").click();
      await role("요청 번호").click();
      await page.getByText("DEMO-008", {exact: true}).waitFor();
      await page.getByLabel("상태 필터").selectOption("완료");
      assert.equal(await table.locator("tbody tr").count(), 2);
      assert.equal(await pager.locator("span").textContent(), "1/1페이지");
      await page.getByRole("searchbox").fill("없는 항목");
      await page.getByText("조건에 맞는 항목이 없습니다.", {exact: true}).waitFor();
      await role("요청 등록").click();
      await page.getByLabel("제목 *").fill("새 업무 요청");
      await page.getByLabel("신청자 *").fill("가상 신청자");
      await page.getByLabel("상세 요청").fill("요청 검토");
      await page.locator("#view-dialog").getByRole("button", {name: "등록", exact: true}).click();
      await page.getByText("새 업무 요청", {exact: true}).waitFor();
      await open(await save("표 검토본"));
      await page.getByText("새 업무 요청", {exact: true}).waitFor();
      assert.equal(await pager.locator("span").textContent(), "1/3페이지");
      await role("관리자 화면").click();
      await role("행 추가").click();
      await page.getByLabel("10행 제목").fill("추가 행");
      assert.equal(await pager.locator("span").textContent(), "3/3페이지");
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
