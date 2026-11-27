"""Exercise typing, lessons, and goals in separate tabs with shared browser storage."""
import json, os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

base = os.getenv("TB_URL", "http://localhost:8781")
prod = base.startswith("https:")
suffix = "" if prod else ".html"
key = "typebloom-progress-v2"
launch = {"executable_path":os.getenv("CHROMIUM_PATH"),"args":["--no-sandbox"]}
if prod and os.getenv("https_proxy"):
    proxy = urlsplit(os.environ["https_proxy"])
    launch["proxy"] = {"server":proxy.scheme+"://"+proxy.netloc}

def storage(page):
    return page.evaluate("key=>JSON.parse(localStorage.getItem(key))",key)

with sync_playwright() as p:
    browser = p.chromium.launch(**launch)
    context = browser.new_context(ignore_https_errors=True, accept_downloads=True)
    context.on("dialog", lambda dialog: dialog.accept())
    typing, lesson, goals = (context.new_page() for _ in range(3))
    errors=[]
    for page,path in [(typing,"/typing"),(lesson,"/lessons"),(goals,"/typing")]:
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(base+path+suffix,wait_until="domcontentloaded")
    expect(typing.locator("#typingPrompt span").first).to_be_visible()
    assert storage(typing) is None, "Opening the pages wrote a progress snapshot"

    goals.locator("#progressButton").click()
    expect(goals.locator("#goalDailyMinutes")).to_have_value("10")
    goals.locator("#goalDailyMinutes").fill("21")
    goals.locator("#goalSettingsForm button[type=submit]").click()
    expect(goals.locator("#goalSaveStatus")).to_have_text("Goals saved on this browser.")

    # Queue the two writes under the same held lock where supported to check that
    # each completion starts from the preceding write, rather than a tab snapshot.
    lock = typing.evaluate("""key=>{
        if(!navigator.locks)return false;
        window.lockReady=false;
        navigator.locks.request(key,()=>new Promise(release=>{window.releaseTestLock=release;window.lockReady=true;}));
        return true;
    }""",key)
    if lock: typing.wait_for_function("window.lockReady")
    typing.locator("#typingInput").fill(typing.locator("#typingPrompt").text_content())
    lesson.locator("#lessonInput").fill(lesson.locator("#lessonPrompt").text_content())
    if lock: typing.evaluate("window.releaseTestLock()")
    expect(typing.locator("#celebration")).to_be_visible()
    expect(lesson.locator(".lesson-choice.completed")).to_have_count(1)
    expect(goals.locator("#progressCompletedLevels")).to_have_text("1 / 60")
    state=storage(goals)
    assert state["touchLessons"]==["1"] and state["goals"]["dailyMinutes"]==21 and len(state["sessions"])==1,state

    with goals.expect_download() as download:
        goals.locator("#exportProgressButton").click()
    file = Path(download.value.path())
    assert json.loads(file.read_text())["data"] == state
    other=browser.new_context(ignore_https_errors=True)
    other.on("dialog", lambda dialog: dialog.accept())
    restored=other.new_page()
    restored.goto(base+"/typing"+suffix,wait_until="domcontentloaded")
    restored.locator("#progressButton").click()
    restored.locator("#progressBackupFile").set_input_files(str(file))
    restored.wait_for_function("k=>JSON.parse(localStorage.getItem(k))?.touchLessons?.includes('1')",arg=key)
    assert storage(restored)==state
    assert not errors,errors
    browser.close()
    print("No passive writes; concurrent lesson and typing saves, goals, and backup all retain progress")
