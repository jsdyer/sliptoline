"""Exercise real Sliptoline paths, local lookup and the non-script fallback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "browser-checks"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def fits(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def exercise(page, url, width):
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(url)
    el = page.locator
    expect(el("#key")).to_have_text("T4 box 22")
    expect(el(".dest strong")).to_have_text("43700")
    fits(page)
    page.screenshot(path=SHOTS / f"lookup-{width}.png", full_page=True)
    if width < 776:
        el("#pick").click()
        expect(el("#sheet-label")).to_be_focused()
    el('[data-key="t4-40"]').click()
    expect(el("#destinations")).to_have_text("Already included")
    if width < 776:
        expect(el("#answer-title")).to_be_focused()
    el("#save").click()
    expect(el("#items li")).to_have_count(1)
    el("#form").select_option("t4fhsa")
    el('[data-key="t4fhsa-22"]').click()
    expect(el(".dest strong")).to_have_text("12905")
    el("#q").fill("43700")
    expect(el("#match-title")).to_contain_text("Line 43700")
    fits(page)
    el('#hits button:has-text("T4FHSA")').click()
    expect(el("#key")).to_have_text("T4FHSA box 30")
    el("#copy").click()
    expect(el("#notice")).to_contain_text("Copied")
    assert page.evaluate("navigator.clipboard.readText()") == url + "#t4fhsa-30"
    el("#save").click()
    expect(el("#items li")).to_have_count(2)
    el("#items li button").first.click()
    expect(el("#items li")).to_have_count(1)
    page.evaluate("window.print = () => window.printed = document.body.classList.contains('printing')")
    el("#print").click()
    assert page.evaluate("window.printed")
    el("#back").click()
    expect(el("#matches")).to_be_visible()
    el("#dismiss").click()
    el("#clear").click()
    expect(el("#list")).to_be_hidden()
    for year in ["2024", "2026"]:
        el("#year").select_option(year)
        expect(el("#year-note")).to_contain_text(year)
        expect(el("#desk")).to_be_hidden()
        expect(el("#q")).to_be_disabled()
    el("#year").select_option("2025")
    el("#q").fill("123-456-789")
    expect(el("#hits button")).to_have_count(0)
    expect(el("#match-note")).to_contain_text("Never enter")
    el("#q").fill("T5 25")
    el("#q").press("Enter")
    expect(el("#hits button")).to_be_focused()
    el("#hits button").press("Enter")
    expect(el("#handoff a").first).to_have_attribute("href", "/fxreceipt/annual-rates/")
    page.goto(url + "#t4ap-20")
    expect(el("#key")).to_have_text("T4A(P) box 20")
    expect(el("#handoff a").first).to_have_attribute("href", "/benefitcalendar/calendars/cpp.ics")
    page.goto(url + "#line-43700")
    expect(el("#match-title")).to_contain_text("Line 43700")
    page.goto(url + "line-43700/")
    expect(el("#match-title")).to_contain_text("Line 43700")
    fits(page)
    page.screenshot(path=SHOTS / f"withholding-{width}.png", full_page=True)
    page.goto(url + "slips/t4/")
    expect(el("#t4-22")).to_contain_text("Line 43700")
    fits(page)
    el("#t4-14 .route a").click()
    expect(el("#key")).to_have_text("T4 box 14")
    fits(page)


def main():
    SHOTS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        shutil.copytree(ROOT / "dist", Path(temp) / "sliptoline")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temp))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
                url = f"http://127.0.0.1:{server.server_port}/sliptoline/"
                page = browser.new_page(permissions=["clipboard-write", "clipboard-read"])
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                requests = []
                page.on("request", lambda request: requests.append(request.url))
                for width in [1280, 390, 320]:
                    exercise(page, url, width)
                assert not errors, errors
                assert all("123-456-789" not in address for address in requests)
                page.route("**/guide.json", lambda route: route.abort())
                page.goto(url)
                expect(page.locator("#offline")).to_contain_text("Search unavailable")
                fallback = browser.new_page(java_script_enabled=False)
                fallback.goto(url)
                expect(fallback.locator("#offline")).to_contain_text("Line 43700")
                fallback.goto(url + "slips/")
                forms = json.loads((ROOT / "dist/guide.json").read_text())["forms"]
                expect(fallback.locator(".entry")).to_have_count(len(forms))
                fallback.goto(url + "slips/t4fhsa/")
                expect(fallback.locator("#t4fhsa-22")).to_contain_text("Line 12905")
                browser.close()
                print("Desktop, phone, narrow phone, unavailable data and no-script checks passed")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
