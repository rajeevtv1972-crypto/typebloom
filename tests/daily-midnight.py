"""Check idle and active Daily Challenge attempts across local midnight."""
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
before = "2026-11-27T23:59:45+05:30"
after = "2026-11-28T00:00:15+05:30"
clock_start = "2026-11-27T23:00:00+05:30"
history = """JSON.parse(localStorage.getItem('typebloom-progress-v2') || '{}').dailyHistory || {}"""

with sync_playwright() as p:
    browser = p.chromium.launch(**launch)
    context = browser.new_context(timezone_id="Asia/Kolkata", ignore_https_errors=True)
    page = context.new_page()
    page.clock.install(time=clock_start)
    page.clock.pause_at(before)
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    prompt = page.locator("#typingPrompt")
    field = page.locator("#typingInput")
    old = prompt.text_content()
    today = page.evaluate("getDailyChallenge('2026-11-28').text")
    assert old and old != today
    field.fill(old[:25])
    page.clock.fast_forward(30_000)
    expect(prompt).to_have_text(old)
    expect(field).to_have_value(old[:25])
    page.clock.fast_forward(32_000)
    expect(page.locator("#celebration")).to_be_visible()
    days = page.evaluate(history)
    assert days["2026-11-27"]["completed"] and "2026-11-28" not in days, days
    expect(page.locator("#nextButton")).to_have_text("Start today's challenge →")
    page.locator("#nextButton").click()
    expect(prompt).to_have_text(today)
    field.fill(today)
    expect(page.locator("#celebration")).to_be_visible()
    days = page.evaluate(history)
    assert all(days[d]["completed"] for d in ("2026-11-27", "2026-11-28")), days
    print("PASS active attempt kept old passage and credited it before new day", flush=True)
    page.close()

    page = context.new_page()
    page.clock.install(time=clock_start)
    page.clock.pause_at(before)
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    expect(page.locator("#typingPrompt")).to_have_text(old)
    page.clock.fast_forward(30_000)
    expect(page.locator("#typingPrompt")).to_have_text(today)
    print("PASS idle passage refreshed at midnight", flush=True)
    page.close()

    page = context.new_page()
    page.clock.set_fixed_time(before)
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    expect(page.locator("#typingPrompt")).to_have_text(old)
    page.clock.set_fixed_time(after)
    # A throttled tab may not run its scheduled callback before the first input.
    page.locator("#typingInput").press(today[0])
    expect(page.locator("#typingPrompt")).to_have_text(today)
    expect(page.locator("#typingInput")).to_have_value(today[0])
    print("PASS first keystroke refreshes stale passage without losing input", flush=True)
    browser.close()
