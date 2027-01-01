from playwright.sync_api import Page, expect

from helpers import upload_fixture, upload_report


def test_shows_the_upload_area_and_versioned_assets_on_first_load(page: Page):
    page.goto("/")

    expect(page.locator("#uploadSection")).to_be_visible()
    expect(page.locator("#workspace")).to_be_hidden()
    expect(page.locator("#reportBar")).to_be_hidden()
    expect(page.locator("#uploadHint")).to_contain_text("4.5 MB")
    expect(page.locator('link[href^="styles.css"]')).to_have_attribute("href", "styles.css?v=6")
    expect(page.locator('script[src^="ui.js"]')).to_have_attribute("src", "ui.js?v=5")


def test_uploads_a_report_and_shows_summaries_tabs_and_products(page: Page):
    page.goto("/")
    upload_report(page)

    expect(page.locator("#uploadSection")).to_be_hidden()
    expect(page.locator("#reportFile")).to_have_text("report.html")
    expect(page.locator("#reportMeta")).to_contain_text("25/10/2026")
    expect(page.locator("#reportMeta")).to_contain_text("6 rows")

    expect(page.locator('[data-summary-value="ub-today"]')).to_have_text("28")
    expect(page.locator('[data-summary-value="ub-balance"]')).to_have_text("26")
    expect(page.locator('[data-summary-value="cheers-today"]')).to_have_text("2")
    expect(page.locator('[data-summary-value="cheers-balance"]')).to_have_text("3")

    expect(page.locator("#todaySection")).to_be_visible()
    expect(page.locator("#productTableBody tr")).to_have_count(6)
    expect(page.locator("#productsSummary")).to_contain_text("6 products")


def test_rejects_unsupported_file_types(page: Page):
    page.goto("/")

    page.set_input_files(
        "#fileInput",
        {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a report"},
    )

    expect(page.locator("#uploadMessage")).to_contain_text("Please select an HTML, HTM, or PDF file.")
    expect(page.locator("#workspace")).to_be_hidden()


def test_rejects_files_over_the_size_limit_before_uploading(page: Page):
    page.goto("/")

    parse_requests = []
    page.on("request", lambda request: parse_requests.append(request) if "/api/parse" in request.url else None)

    page.set_input_files(
        "#fileInput",
        {"name": "oversized.html", "mimeType": "text/html", "buffer": b"a" * (int(4.5 * 1024 * 1024) + 1024)},
    )

    expect(page.locator("#uploadMessage")).to_contain_text("maximum upload size is 4.5 MB")
    assert parse_requests == []


def test_a_failed_upload_keeps_the_last_good_report(page: Page):
    page.goto("/")
    upload_report(page)

    upload_fixture(page, "no-table.html")
    expect(page.locator("#uploadMessage")).to_contain_text('Table with "Slno" header not found')

    expect(page.locator("#reportBar")).to_be_visible()
    expect(page.locator("#reportFile")).to_have_text("report.html")
    expect(page.locator('[data-summary-value="ub-today"]')).to_have_text("28")
    expect(page.locator("#productTableBody tr")).to_have_count(6)


def test_a_zero_row_upload_keeps_the_last_good_report(page: Page):
    page.goto("/")
    upload_report(page)

    upload_fixture(page, "empty-table.html")
    expect(page.locator("#uploadMessage")).to_contain_text("No product rows were found")

    expect(page.locator("#reportBar")).to_be_visible()
    expect(page.locator('[data-summary-value="ub-today"]')).to_have_text("28")
    expect(page.locator("#productTableBody tr")).to_have_count(6)
