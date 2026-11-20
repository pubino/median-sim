import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    expect,
    sync_playwright,
)

BUILD = Path(__file__).resolve().parents[1] / "build"


class BrowserTest(unittest.TestCase):
    server: ThreadingHTTPServer
    thread: threading.Thread
    playwright: Playwright
    browser: Browser
    context: BrowserContext
    page: Page

    @classmethod
    def setUpClass(cls) -> None:
        if not (BUILD / "site/index.html").is_file():
            raise RuntimeError("Build the site before running browser tests.")
        # Serve from a subdirectory to match a GitHub project Pages URL.
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=BUILD)
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.thread.join, 5)
        cls.addClassCleanup(cls.server.shutdown)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self) -> None:
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}/site/"

    def test_repeats_seeded_samples_and_scrubs_iterations(self) -> None:
        self.page.goto(self.base_url)
        generate = self.page.get_by_role("button", name="Generate sample")
        expect(generate).to_be_enabled(timeout=45_000)
        expect(self.page.locator("#iteration-value")).to_have_text("0 of 10")
        distance = self.page.locator("#weiszfeld")
        before = float(distance.inner_text())
        plot = self.page.locator("#plot")
        first = plot.evaluate("(canvas) => canvas.toDataURL()")

        slider = self.page.get_by_role("slider", name="Weiszfeld iteration")
        slider.press("End")
        expect(self.page.locator("#iteration-value")).to_have_text("10 of 10")
        self.assertLess(float(distance.inner_text()), before)
        self.assertNotEqual(plot.evaluate("(canvas) => canvas.toDataURL()"), first)
        generate.click()
        expect(generate).to_be_enabled()
        expect(self.page.locator("#iteration-value")).to_have_text("0 of 10")
        self.assertEqual(plot.evaluate("(canvas) => canvas.toDataURL()"), first)

        self.page.get_by_role("button", name="Play iterations").click()
        expect(self.page.locator("#iteration-value")).not_to_have_text("0 of 10")
        self.page.get_by_role("button", name="Pause iterations").click()
        self.page.get_by_role("spinbutton", name="Points").fill("1")
        generate.click()
        expect(distance).to_have_text("0.0000")
        slider.press("End")
        expect(distance).to_have_text("0.0000")
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assertTrue(
            self.page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        )

    def test_runtime_failure_shows_retry(self) -> None:
        self.page.route("**/vendor/pyodide.js", lambda route: route.abort())
        self.page.goto(self.base_url)
        expect(self.page.get_by_role("alert")).to_contain_text("Python could not load")
        expect(
            self.page.get_by_role("button", name="Reload", exact=True)
        ).to_be_visible()
