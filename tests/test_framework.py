"""Self-tests: prove the checks detect problems, not only that good pages pass."""
import json

import pytest

from config.settings import load_settings
from utilities.report_generator import TestResult, generate_reports
from utilities.screenshot import safe_filename, take_screenshot
from utilities.validators import (
    broken_images, broken_links, build_url, collect_links, images_without_alt,
    missing_anchors, missing_elements, title_problems,
)


@pytest.mark.unit
@pytest.mark.parametrize("base,path,expected", [
    ("https://a.test", "/", "https://a.test"),
    ("https://a.test/app", "/x.html", "https://a.test/app/x.html"),
    ("https://a.test", "https://b.test/y", "https://b.test/y"),
])
def test_build_url(base, path, expected):
    assert build_url(base, path) == expected


@pytest.mark.unit
def test_title_problems():
    assert title_problems("  ")
    assert title_problems("Home", "Shop")
    assert not title_problems("My Shop", "shop")


@pytest.mark.unit
@pytest.mark.parametrize("name,value", [
    ("BASE_URL", "example.com"), ("BROWSER_NAME", "opera"),
    ("TIMEOUT_MS", "-1"), ("HEADLESS", "maybe"),
])
def test_invalid_settings_are_rejected(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        load_settings()


@pytest.mark.unit
def test_report_escapes_content_and_counts_results(tmp_path):
    results = [TestResult("a", "passed"), TestResult("<b>", "failed", message="<script>")]
    html_path, json_path = generate_reports(results, "local", tmp_path / "h", tmp_path / "j")
    html = html_path.read_text(encoding="utf-8")
    assert "<script>" not in html and "&lt;script&gt;" in html
    summary = json.loads(json_path.read_text(encoding="utf-8"))["summary"]
    assert (summary["total"], summary["passed"], summary["failed"]) == (2, 1, 1)


@pytest.mark.unit
def test_safe_filename():
    assert safe_filename("tests/a.py::t[/]") == "tests_a_py_t"


@pytest.mark.ui
def test_checks_detect_defects(page, base_url, tmp_path):
    page.goto(base_url)
    page.set_content(
        '<a href="#nowhere">x</a><a href="%s/missing.html">y</a>'
        '<img src="%s/none.png"><p hidden id="h">h</p>' % (base_url, base_url)
    )
    page.wait_for_load_state("load")
    assert missing_anchors(page) == ["#nowhere"]
    assert any("HTTP 404" in item for item in broken_links(page, collect_links(page)))
    assert broken_images(page) and images_without_alt(page)
    assert missing_elements(page, ("#h", "#absent")) == ["#h: not visible", "#absent: not found"]
    shot = take_screenshot(page, "self test", tmp_path)
    assert shot and shot.stat().st_size > 0
