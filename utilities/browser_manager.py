"""Start and stop Playwright browsers."""
from __future__ import annotations

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, sync_playwright

from config.settings import Settings
from utilities.logger import get_logger

log = get_logger("browser")


class BrowserStartError(RuntimeError):
    """The browser could not be launched."""


class BrowserManager:
    """Owns one browser; hands out an isolated page (fresh context) per test."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._playwright = None
        self._browser = None

    def start(self) -> "BrowserManager":
        try:
            self._playwright = sync_playwright().start()
            options: dict = {"headless": self.settings.headless}
            if self.settings.executable_path:
                options["executable_path"] = self.settings.executable_path
            self._browser = getattr(self._playwright, self.settings.browser).launch(**options)
        except PlaywrightError as exc:
            self.stop()
            log.error("Browser launch failed: %s", exc)
            raise BrowserStartError(
                f"Could not start {self.settings.browser}. "
                f"Run: python -m playwright install {self.settings.browser}\n{exc}"
            ) from exc
        log.info("Started %s (headless=%s)", self.settings.browser, self.settings.headless)
        return self

    def new_page(self) -> Page:
        if self._browser is None:
            raise BrowserStartError("Browser is not started; call start() first.")
        context = self._browser.new_context(viewport={"width": 1366, "height": 768})
        context.set_default_timeout(self.settings.timeout_ms)
        return context.new_page()

    def stop(self) -> None:
        for resource, method in ((self._browser, "close"), (self._playwright, "stop")):
            if resource is None:
                continue
            try:
                getattr(resource, method)()
            except Exception:  # cleanup must never hide the original error
                log.warning("Error during browser %s", method, exc_info=True)
        self._browser = self._playwright = None

    def __enter__(self) -> "BrowserManager":
        return self.start()

    def __exit__(self, *exc_info: object) -> None:
        self.stop()
