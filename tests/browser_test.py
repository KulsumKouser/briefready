"""Optional end-to-end browser test (needs:  pip install playwright  and  playwright install chromium).
Start the app first (py app.py), then run:  py tests/browser_test.py
Set BASE_URL to test the live site, for example:  set BASE_URL=https://your-app.onrender.com
"""
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:5000")
REPLY = ("Ordering is not needed for now. The deadline is 20 December. It will have 5 pages: home, menu, about, "
         "gallery and contact. Budget is Rs 30,000. By modern I mean clean and light colours like apple.com.")


def check(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    return ok


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1300, "height": 1000})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    results = []
    pg.goto(BASE, timeout=90000)
    results.append(check("empty state is shown before any request", pg.locator("#empty").is_visible()))
    pg.click("#go")
    results.append(check("empty submit shows a message", "at least one sentence" in pg.inner_text("#msg")))
    pg.click("text=Bakery website")
    pg.dblclick("#go")
    pg.wait_for_selector("#results", state="visible", timeout=90000)
    results.append(check("brief is created (3 of 9 key details)", "3 of 9" in pg.inner_text("#mtext")))
    results.append(check("evidence is highlighted in the request", pg.locator(".evidence mark").count() >= 5))
    pg.locator(".evidence mark", has_text="ASAP").first.click()
    results.append(check("clicking a highlight selects its point", pg.locator(".item.sel").count() == 1))
    pg.click("#t-qs")
    results.append(check("three 'ask first' questions are shown", pg.locator(".askcard").count() == 3))
    pg.click("#t-reply")
    pg.fill("#reply", REPLY)
    pg.click("#applyreply")
    pg.wait_for_selector(".changes")
    results.append(check("reply update raises the readiness", "5 of 9" in pg.inner_text("#mtext")))
    results.append(check("a budget conflict is flagged", "conflict" in pg.inner_text(".changes").lower()))
    pg.reload()
    pg.wait_for_selector("#results", state="visible")
    results.append(check("results survive a refresh", pg.locator(".item").count() > 5))
    pg.click("#clear")
    results.append(check("clear returns to the empty state", pg.locator("#empty").is_visible()))
    results.append(check("no JavaScript errors", not errors))
    b.close()
print("\n%d of %d checks passed" % (sum(results), len(results)))
raise SystemExit(0 if all(results) else 1)
