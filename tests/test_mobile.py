import pytest
from playwright.sync_api import Page, expect

from helpers import upload_report


@pytest.mark.browser_context_args(viewport={"width": 390, "height": 844})
def test_does_not_overflow_and_uses_two_summary_columns(page: Page):
    page.goto("/")
    upload_report(page)

    metrics = page.evaluate("""() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        gridColumns: getComputedStyle(document.querySelector('.summary-tabs')).gridTemplateColumns.split(' ').length,
        searchPosition: getComputedStyle(document.getElementById('searchSection')).position,
        tableOverflow: getComputedStyle(document.getElementById('productTableWrap')).overflowX
    })""")

    assert metrics["scrollWidth"] <= metrics["clientWidth"]
    assert metrics["gridColumns"] == 2
    assert metrics["searchPosition"] == "static"
    assert metrics["tableOverflow"] in ("auto", "scroll")
    expect(page.locator("#productTableBody tr")).to_have_count(6)
