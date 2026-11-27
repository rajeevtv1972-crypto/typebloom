import os
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
pr=urlsplit(os.environ['https_proxy']);BASE=os.getenv('TB_URL','http://localhost:8782')
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),args=['--no-sandbox'],**({'proxy':{'server':pr.scheme+'://'+pr.netloc}} if BASE.startswith('https:') else {}))
 t=browser.new_page(ignore_https_errors=True)
 t.goto(BASE+('/typing' if BASE.startswith('https:') else '/typing.html'),wait_until='domcontentloaded')
 txt='Start 👋 and type these words correctly.'
 t.locator('#customTextSource').fill(txt)
 t.locator('#startCustomButton').click()
 expect(t.locator('#challengeTitle')).to_have_text('Type your own words')
 t.locator('#typingInput').fill(txt[:18])
 print('Snippet accuracy',t.locator('#accuracyStat').inner_text(),'green',t.locator('#typingPrompt span.correct').count(),flush=True)
 expect(t.locator('#accuracyStat')).to_have_text('100%')
 assert t.locator('#typingPrompt span.correct').count()==18
 browser.close()
