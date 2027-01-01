from pathlib import Path

from playwright.sync_api import Page, expect

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def upload_fixture(page: Page, filename: str):
    page.set_input_files("#fileInput", FIXTURES / filename)


def upload_report(page: Page):
    upload_fixture(page, "report.html")
    expect(page.locator("#reportBar")).to_be_visible()
    expect(page.locator('[data-summary-value="ub-today"]')).to_have_text("28")


def upload_report_and_wait(page: Page):
    with page.expect_response(
        lambda response: "/api/parse" in response.url and response.request.method == "POST"
    ):
        upload_fixture(page, "report.html")
    expect(page.locator('[data-summary-value="ub-today"]')).to_have_text("28")


def search(page: Page, query: str):
    page.fill("#searchInput", query)
    page.press("#searchInput", "Enter")
