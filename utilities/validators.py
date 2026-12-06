"""Page checks. Functions return data or lists of problems; tests do the asserting."""
from __future__ import annotations

import time
from dataclasses import dataclass
from urllib.parse import urldefrag, urljoin, urlsplit

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page

from utilities.logger import get_logger

log = get_logger("validators")


@dataclass(frozen=True)
class LoadResult:
    url: str
    status: int | None
    seconds: float


def build_url(base_url: str, path: str) -> str:
    """Join a page path onto the base URL, keeping any sub-folder in the base."""
    if path.lower().startswith(("http://", "https://")):
        return path
    if path in ("", "/"):
        return base_url
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def load_page(page: Page, url: str) -> LoadResult:
    start = time.perf_counter()
    response = page.goto(url, wait_until="load")
    seconds = time.perf_counter() - start
    status = response.status if response else None
    log.info("Loaded %s status=%s in %.2fs", url, status, seconds)
    return LoadResult(url=url, status=status, seconds=seconds)


def title_problems(title: str, expected: str = "") -> list[str]:
    if not title.strip():
        return ["Page title is empty"]
    if expected and expected.lower() not in title.lower():
        return [f"Title {title!r} does not contain {expected!r}"]
    return []


def missing_elements(page: Page, selectors: tuple[str, ...]) -> list[str]:
    """Selectors that match nothing, or whose first match is not visible."""
    problems = []
    for selector in selectors:
        locator = page.locator(selector)
        if locator.count() == 0:
            problems.append(f"{selector}: not found")
        elif not locator.first.is_visible():
            problems.append(f"{selector}: not visible")
    return problems


def images_without_alt(page: Page) -> list[str]:
    return page.eval_on_selector_all("img:not([alt])", "els => els.map(e => e.src)")


def broken_images(page: Page) -> list[str]:
    return page.eval_on_selector_all(
        "img[src]",
        "els => els.filter(e => e.complete && e.naturalWidth === 0).map(e => e.src)",
    )


def collect_links(page: Page) -> list[str]:
    """Unique absolute http(s) links on the current page."""
    hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
    return list(dict.fromkeys(h for h in hrefs if urlsplit(h).scheme in ("http", "https")))


def missing_anchors(page: Page) -> list[str]:
    """Same-page '#fragment' links that point at no element."""
    return page.evaluate(
        """() => [...document.querySelectorAll('a[href^="#"]')]
            .map(a => a.getAttribute('href'))
            .filter(h => {
                const id = decodeURIComponent(h.slice(1));
                return id && id !== 'top' && !document.getElementById(id)
                    && !document.getElementsByName(id).length;
            })"""
    )


def broken_links(page: Page, links: list[str], include_external: bool = False,
                 timeout_ms: int = 15000) -> list[str]:
    """Request each link and report those that fail or return status >= 400."""
    origin = urlsplit(page.url).netloc
    problems = []
    checked: set[str] = set()
    for link in links:
        url = urldefrag(link)[0]
        if url in checked or (not include_external and urlsplit(url).netloc != origin):
            continue
        checked.add(url)
        try:
            response = page.request.get(url, timeout=timeout_ms)
            if response.status >= 400:
                problems.append(f"{url} -> HTTP {response.status}")
        except PlaywrightError as exc:
            problems.append(f"{url} -> {str(exc).splitlines()[0]}")
    log.info("Checked %d links, %d broken", len(checked), len(problems))
    return problems
