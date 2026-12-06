"""PT: page titles exist, match expectations and are unique."""
import pytest

from utilities.validators import title_problems

pytestmark = pytest.mark.ui


def test_page_has_expected_title(open_page, page_path, settings):
    page = open_page(page_path)
    problems = title_problems(page.title(), settings.expected_title)
    assert not problems, "; ".join(problems)


def test_page_titles_are_unique(open_page, settings):
    if len(settings.pages) < 2:
        pytest.skip("Needs at least two pages in TEST_PAGES")
    titles = [open_page(path).title() for path in settings.pages]
    assert len(titles) == len(set(titles)), f"Duplicate titles: {titles}"
