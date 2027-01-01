from playwright.sync_api import Page, expect

from helpers import search, upload_report


def test_renders_every_product_and_sorts_by_column(page: Page):
    page.goto("/")
    upload_report(page)

    rows = page.locator("#productTableBody tr")
    expect(rows).to_have_count(6)
    expect(rows.first).to_contain_text("1607B5019GBS")

    page.click('.sort-button[data-sort="code"]')
    expect(rows.first).to_contain_text("3143B5124GBS")
    expect(page.locator('th:has(.sort-button[data-sort="code"])')).to_have_attribute("aria-sort", "descending")

    page.click('.sort-button[data-sort="closingStock"]')
    expect(rows.first).to_contain_text("1661B5029GBS")
    expect(page.locator('th:has(.sort-button[data-sort="closingStock"])')).to_have_attribute("aria-sort", "ascending")


def test_filters_the_table_and_clears_the_filter(page: Page):
    page.goto("/")
    upload_report(page)

    page.fill("#productFilter", "KFL")
    expect(page.locator("#productTableBody tr")).to_have_count(1)
    expect(page.locator("#productsSummary")).to_contain_text("1 shown")
    expect(page.locator("#clearProductFilter")).to_be_visible()

    page.click("#clearProductFilter")
    expect(page.locator("#productTableBody tr")).to_have_count(6)
    expect(page.locator("#productFilter")).to_have_value("")
    expect(page.locator("#productsSummary")).not_to_contain_text("shown")


def test_shows_an_empty_state_when_no_product_matches_the_filter(page: Page):
    page.goto("/")
    upload_report(page)

    page.fill("#productFilter", "ZZZ")
    expect(page.locator("#productTableEmpty")).to_be_visible()
    expect(page.locator("#productTableEmpty")).to_have_text("No products match this filter.")
    expect(page.locator("#productTableBody tr")).to_have_count(0)


def test_highlights_matching_text_in_the_table(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "500ML")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(5)
    expect(page.locator("#productTableBody tr.search-match mark").first).to_have_text("500ML")
