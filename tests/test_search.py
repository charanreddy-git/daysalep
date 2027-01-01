from playwright.sync_api import Page, expect

from helpers import search, upload_report, upload_report_and_wait


def test_finds_a_product_by_exact_code(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "1661B5016GBS")

    expect(page.locator("#searchMessage")).to_contain_text("Product 1661B5016GBS")
    expect(page.locator("#searchMessage")).to_contain_text("Sale: 12 cases (144 bottles)")
    expect(page.locator("#searchMessage")).to_contain_text("Closing stock: 8")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(1)
    expect(page.locator("#productTableBody tr.search-match mark")).to_contain_text("1661B5016GBS")


def test_matches_partial_descriptions_and_lists_every_match(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "KF")

    expect(page.locator("#searchMessage")).to_contain_text('3 products match "KF"')
    expect(page.locator("#searchResults .search-result")).to_have_count(3)
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(3)


def test_matches_partial_product_codes(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "1661B50")

    expect(page.locator("#searchResults .search-result")).to_have_count(3)
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(3)


def test_selecting_a_search_result_narrows_to_that_product(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "KF")
    page.locator("#searchResults .search-result", has_text="1661B5029GBS").click()

    expect(page.locator("#searchInput")).to_have_value("1661B5029GBS")
    expect(page.locator("#searchMessage")).to_contain_text("Product 1661B5029GBS")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(1)


def test_clears_the_search_and_offers_recent_searches(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "KFL")
    expect(page.locator("#clearSearchBtn")).to_be_visible()

    page.click("#clearSearchBtn")
    expect(page.locator("#searchInput")).to_have_value("")
    expect(page.locator("#searchMessage")).to_be_hidden()
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(0)
    expect(page.locator("#recentSearches")).to_be_visible()
    expect(page.locator("#recentSearches .recent-chip")).to_have_text("KFL")

    page.locator("#recentSearches .recent-chip").click()
    expect(page.locator("#searchInput")).to_have_value("KFL")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(1)


def test_slash_focuses_search_and_escape_clears_it(page: Page):
    page.goto("/")
    upload_report(page)

    page.locator("body").click(position={"x": 5, "y": 5})
    page.keyboard.press("/")
    expect(page.locator("#searchInput")).to_be_focused()

    page.keyboard.type("KFL")
    page.keyboard.press("Enter")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(1)

    page.keyboard.press("Escape")
    expect(page.locator("#searchInput")).to_have_value("")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(0)


def test_search_persists_across_tabs_and_a_new_upload(page: Page):
    page.goto("/")
    upload_report(page)

    search(page, "1661B5016GBS")
    page.click("#tabCheersToday")
    expect(page.locator("#searchInput")).to_have_value("1661B5016GBS")
    expect(page.locator("#searchMessage")).to_contain_text("Closing stock: 8")

    upload_report_and_wait(page)
    expect(page.locator("#searchInput")).to_have_value("1661B5016GBS")
    expect(page.locator("#searchMessage")).to_contain_text("Product 1661B5016GBS")
    expect(page.locator("#productTableBody tr.search-match")).to_have_count(1)
    expect(page.locator("#tabCheersToday")).to_have_attribute("aria-selected", "true")
