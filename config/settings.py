"""Central configuration. Every value can be overridden by an environment variable."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEMO_SITE_DIR = ROOT_DIR / "demo_site"
LOG_DIR = ROOT_DIR / "logs"
SCREENSHOT_DIR = ROOT_DIR / "screenshots"
HTML_REPORT_DIR = ROOT_DIR / "reports" / "html_reports"
RESULTS_DIR = ROOT_DIR / "test_results"

SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit")

# Expectations that match the bundled demo site.
_DEMO_PAGES = "/,/about.html,/contact.html"
_DEMO_TITLE = "Demo Site"
_DEMO_SELECTORS = "header,nav,main h1,footer"
_DEMO_FORM_PAGE = "/contact.html"
_DEMO_FORM_SELECTORS = "#name,#email,#message,button[type=submit]"


@dataclass(frozen=True)
class Settings:
    base_url: str  # empty string means "serve the bundled demo site"
    browser: str
    headless: bool
    timeout_ms: int
    max_load_seconds: float
    pages: tuple[str, ...]
    expected_title: str
    required_selectors: tuple[str, ...]
    form_page: str
    form_selectors: tuple[str, ...]
    check_external_links: bool
    executable_path: str


def _split(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


def _flag(name: str, default: bool) -> bool:
    value = os.getenv(name, "").strip().lower()
    if not value:
        return default
    if value in ("1", "true", "yes", "on"):
        return True
    if value in ("0", "false", "no", "off"):
        return False
    raise ValueError(f"{name} must be true or false, got {value!r}")


def _positive_number(name: str, default: float) -> float:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        raise ValueError(f"{name} must be a number, got {raw!r}") from None
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero, got {raw!r}")
    return value


def load_settings() -> Settings:
    """Read settings from the environment, falling back to demo-site defaults."""
    base_url = os.getenv("BASE_URL", "").strip()
    demo = not base_url
    if base_url and not base_url.lower().startswith(("http://", "https://")):
        raise ValueError(f"BASE_URL must start with http:// or https://, got {base_url!r}")

    browser = os.getenv("BROWSER_NAME", "chromium").strip().lower()
    if browser not in SUPPORTED_BROWSERS:
        raise ValueError(f"BROWSER_NAME must be one of {SUPPORTED_BROWSERS}, got {browser!r}")

    pages = _split(os.getenv("TEST_PAGES", _DEMO_PAGES if demo else "/")) or ("/",)

    return Settings(
        base_url=base_url,
        browser=browser,
        headless=_flag("HEADLESS", True),
        timeout_ms=int(_positive_number("TIMEOUT_MS", 15000)),
        max_load_seconds=_positive_number("MAX_LOAD_SECONDS", 5.0),
        pages=pages,
        expected_title=os.getenv("EXPECTED_TITLE", _DEMO_TITLE if demo else "").strip(),
        required_selectors=_split(os.getenv("REQUIRED_SELECTORS", _DEMO_SELECTORS if demo else "body")),
        form_page=os.getenv("FORM_PAGE", _DEMO_FORM_PAGE if demo else "").strip(),
        form_selectors=_split(os.getenv("FORM_SELECTORS", _DEMO_FORM_SELECTORS if demo else "")),
        check_external_links=_flag("CHECK_EXTERNAL_LINKS", False),
        executable_path=os.getenv("BROWSER_EXECUTABLE_PATH", "").strip(),
    )
