"""Shared fixtures and pytest hooks (screenshots on failure, report generation)."""
from __future__ import annotations

import pytest

from config.settings import DEMO_SITE_DIR, HTML_REPORT_DIR, RESULTS_DIR, load_settings
from utilities.browser_manager import BrowserManager
from utilities.demo_server import serve_directory
from utilities.logger import get_logger
from utilities.report_generator import TestResult, generate_reports
from utilities.screenshot import take_screenshot
from utilities.validators import build_url, load_page

log = get_logger("pytest")
_results: dict[str, TestResult] = {}


def pytest_configure(config):
    _results.clear()
    try:
        config.framework_settings = load_settings()
    except ValueError as exc:
        raise pytest.UsageError(f"Invalid configuration: {exc}") from exc


def pytest_generate_tests(metafunc):
    if "page_path" in metafunc.fixturenames:
        pages = metafunc.config.framework_settings.pages
        metafunc.parametrize("page_path", pages, ids=list(pages))


@pytest.fixture(scope="session")
def settings(pytestconfig):
    return pytestconfig.framework_settings


@pytest.fixture(scope="session")
def base_url(settings):
    if settings.base_url:
        yield settings.base_url
    else:
        with serve_directory(DEMO_SITE_DIR) as url:
            yield url


@pytest.fixture(scope="session")
def browser_manager(settings):
    with BrowserManager(settings) as manager:
        yield manager


@pytest.fixture
def page(browser_manager):
    new_page = browser_manager.new_page()
    yield new_page
    new_page.context.close()


@pytest.fixture
def open_page(page, base_url):
    """Open a path on the target site and fail clearly on an HTTP error."""

    def _open(path: str):
        result = load_page(page, build_url(base_url, path))
        assert result.status is not None and result.status < 400, (
            f"{result.url} returned HTTP {result.status}"
        )
        return page

    return _open


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        path = take_screenshot(item.funcargs["page"], item.nodeid)
        if path:
            report.screenshot_path = str(path)


def _classify(report) -> str:
    if hasattr(report, "wasxfail"):
        return "xfailed" if report.skipped else "xpassed"
    if report.failed and report.when != "call":
        return "error"
    return report.outcome


def pytest_runtest_logreport(report):
    result = _results.get(report.nodeid)
    if result is None:
        result = _results[report.nodeid] = TestResult(report.nodeid, "passed")
    result.duration += report.duration
    if report.passed and not hasattr(report, "wasxfail"):
        return
    result.outcome = _classify(report)
    result.message += f"[{report.when}] {report.longreprtext}\n"
    result.screenshot = getattr(report, "screenshot_path", result.screenshot)
    if report.failed:
        log.error("%s %s during %s", report.nodeid, result.outcome, report.when)


def pytest_collectreport(report):
    if report.failed:
        _results[report.nodeid] = TestResult(report.nodeid, "error", message=report.longreprtext)


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if not _results or config.option.collectonly:
        return
    target = config.framework_settings.base_url or "bundled demo site (local)"
    try:
        html_path, json_path = generate_reports(
            list(_results.values()), target, HTML_REPORT_DIR, RESULTS_DIR
        )
    except OSError as exc:
        log.error("Could not write reports: %s", exc)
        terminalreporter.write_line(f"Could not write reports: {exc}", red=True)
        return
    terminalreporter.write_line(f"HTML report: {html_path}")
    terminalreporter.write_line(f"JSON results: {json_path}")
