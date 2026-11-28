"""Check that a blank timed-out Daily Challenge never writes progress."""
import os
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

base = os.getenv("TB_URL", "http://localhost:8782")
prod = base.startswith("https:")
launch = {"executable_path": os.getenv("CHROMIUM_PATH"), "args": ["--no-sandbox"]}
if prod and os.getenv("https_proxy"):
    proxy = urlsplit(os.environ["https_proxy"])
    launch["proxy"] = {"server": proxy.scheme + "://" + proxy.netloc}
url = base + "/typing" + ("" if prod else ".html") + "?daily=1"
storage = "() => localStorage.getItem('typebloom-progress-v2')"
history = "() => JSON.parse(localStorage.getItem('typebloom-progress-v2') || '{}').dailyHistory || {}"

with sync_playwright() as p:
    browser = p.chromium.launch(**launch)
    context = browser.new_context(timezone_id="Asia/Kolkata", ignore_https_errors=True,
                                  viewport={"width": 390, "height": 844}, has_touch=True)
    context.route("**/*", lambda route: route.continue_()
                  if urlsplit(route.request.url).netloc == urlsplit(base).netloc
                  else route.abort())
    page = context.new_page()
    day = "2026-11-28"
    before = "2026-11-28T23:56:30+05:30"
    page.clock.install(time=day + "T22:00:00+05:30")
    page.clock.pause_at(before)
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    field = page.locator("#typingInput")
    result = page.locator("#celebration")
    title = page.locator("#celebrationTitle")
    retry = page.locator("#nextButton")
    prompt = page.locator("#typingPrompt").text_content()
    initial = page.evaluate(storage)
    page.clock.fast_forward(61_000)
    expect(result).to_be_hidden()
    assert page.evaluate(storage) == initial
    field.press(prompt[0])
    field.press("Backspace")
    page.clock.fast_forward(61_000)
    expect(result).to_be_visible()
    if os.getenv("TB_EXPECT_OLD_BUG") == "1":
        expect(title).to_contain_text("kept the bloom alive")
        assert page.evaluate(history)[day]["completed"]
        print("Reproduced live: a deleted answer earned a completed day.")
    else:
        expect(title).to_have_text("No score this time")
        expect(page.locator("#resultDetails")).to_be_hidden()
        assert page.evaluate(storage) == initial
        expect(retry).to_have_text("Try again →")
        page.clock.run_for(32)
        expect(retry).to_be_focused()
        page.keyboard.press("Enter")
        page.clock.run_for(32)
        expect(field).to_be_focused()
        field.fill("x" * 25)
        page.clock.fast_forward(61_000)
        expect(title).to_contain_text("accuracy comes first")
        assert not page.evaluate(history)[day]["completed"]
        retry.click()
        today = page.locator("#typingPrompt").text_content()
        field.fill(today[:25])
        page.clock.fast_forward(61_000)
        expect(title).to_contain_text("kept the bloom alive")
        completed = page.evaluate(history)
        assert completed[day]["completed"] and "2026-11-29" not in completed
        retry.click()
        saved = page.evaluate(storage)
        field.fill(" ")
        page.clock.fast_forward(61_000)
        expect(title).to_have_text("No score this time")
        assert page.evaluate(storage) == saved
        print("PASS untouched, deleted, incorrect, accurate across midnight, and whitespace-only attempts")
    browser.close()
