"""Screenshot capture."""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from playwright.sync_api import Page

from config.settings import SCREENSHOT_DIR
from utilities.logger import get_logger

log = get_logger("screenshot")


def safe_filename(name: str, limit: int = 100) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")
    return cleaned[-limit:] or "screenshot"


def take_screenshot(page: Page, name: str, directory: Path = SCREENSHOT_DIR) -> Path | None:
    """Save a full-page PNG. Returns None (and logs) if capture fails."""
    try:
        directory.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        path = directory / f"{safe_filename(name)}_{stamp}.png"
        page.screenshot(path=str(path), full_page=True)
    except Exception:
        log.warning("Screenshot failed for %s", name, exc_info=True)
        return None
    log.info("Saved screenshot %s", path)
    return path
