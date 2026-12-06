"""PL: each configured page loads successfully and quickly."""
import pytest

from utilities.validators import build_url, load_page

pytestmark = pytest.mark.ui


def test_page_returns_success_status(page, base_url, page_path):
    result = load_page(page, build_url(base_url, page_path))
    assert result.status is not None and result.status < 400, f"HTTP {result.status}"


def test_page_loads_within_time_limit(page, base_url, page_path, settings):
    result = load_page(page, build_url(base_url, page_path))
    assert result.status is not None and result.status < 400, f"HTTP {result.status}"
    assert result.seconds <= settings.max_load_seconds, (
        f"Took {result.seconds:.2f}s, limit is {settings.max_load_seconds}s"
    )


def test_page_has_no_uncaught_script_errors(page, open_page, page_path):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    open_page(page_path)
    page.wait_for_timeout(250)
    assert not errors, "\n".join(errors)
