"""EV: required elements, images and form controls."""
import pytest

from utilities.validators import broken_images, images_without_alt, missing_elements

pytestmark = pytest.mark.ui


def test_required_elements_are_visible(open_page, page_path, settings):
    page = open_page(page_path)
    problems = missing_elements(page, settings.required_selectors)
    assert not problems, "\n".join(problems)


def test_images_load_and_have_alt_text(open_page, page_path):
    page = open_page(page_path)
    assert not broken_images(page), f"Broken images: {broken_images(page)}"
    assert not images_without_alt(page), f"Images without alt: {images_without_alt(page)}"


def test_form_controls_are_visible_and_enabled(open_page, settings):
    if not settings.form_page or not settings.form_selectors:
        pytest.skip("Set FORM_PAGE and FORM_SELECTORS to check a form")
    page = open_page(settings.form_page)
    problems = missing_elements(page, settings.form_selectors)
    assert not problems, "\n".join(problems)
    disabled = [s for s in settings.form_selectors if not page.locator(s).first.is_enabled()]
    assert not disabled, f"Disabled controls: {disabled}"


def test_demo_form_submission_shows_confirmation(open_page, settings):
    if settings.base_url:
        pytest.skip("Demo-site only: never submits forms on a real website")
    page = open_page("/contact.html")
    page.fill("#name", "Test User")
    page.fill("#email", "test@example.com")
    page.fill("#message", "Hello")
    page.click("button[type=submit]")
    assert page.locator("#status").inner_text() == "Thank you, Test User."
