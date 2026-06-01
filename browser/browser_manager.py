import time
import os
from playwright.sync_api import sync_playwright
from config import settings

class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=settings.HEADLESS)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    def navigate(self, url):
        self.page.goto(url, timeout=settings.BROWSER_TIMEOUT, wait_until="domcontentloaded")
        # Give the page a short moment to render any async components
        self.page.wait_for_timeout(1000)
        return self.page

    def take_screenshot(self, name_prefix="screenshot"):
        timestamp = int(time.time())
        filename = f"{name_prefix}_{timestamp}.png"
        filepath = os.path.join(settings.SCREENSHOTS_DIR, filename)
        self.page.screenshot(path=filepath, full_page=True)
        return filepath

    def stop(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
