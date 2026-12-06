"""LK: links and in-page anchors resolve."""
import pytest

from utilities.validators import broken_links, collect_links, missing_anchors

pytestmark = pytest.mark.ui


def test_no_broken_links(open_page, page_path, settings):
    page = open_page(page_path)
    links = collect_links(page)
    if not links:
        pytest.skip("No http(s) links on this page")
    broken = broken_links(page, links, settings.check_external_links, settings.timeout_ms)
    assert not broken, "\n".join(broken)


def test_no_missing_anchor_targets(open_page, page_path):
    page = open_page(page_path)
    missing = missing_anchors(page)
    assert not missing, f"Anchors with no target: {missing}"
