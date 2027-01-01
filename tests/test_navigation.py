import re

from playwright.sync_api import Page, expect

from helpers import upload_report


def test_switches_tabs_by_click_and_keyboard(page: Page):
    page.goto("/")
    upload_report(page)

    page.click("#tabUbBalance")
    expect(page.locator("#balanceSection")).to_be_visible()
    expect(page.locator("#todaySection")).to_be_hidden()
    expect(page.locator("#tabUbBalance")).to_have_attribute("aria-selected", "true")
    expect(page.locator("#tabUbToday")).to_have_attribute("tabindex", "-1")

    page.focus("#tabUbBalance")
    page.keyboard.press("ArrowRight")
    expect(page.locator("#tabCheersToday")).to_be_focused()
    expect(page.locator("#cheersTodaySection")).to_be_visible()

    page.keyboard.press("End")
    expect(page.locator("#tabCheersBalance")).to_be_focused()
    expect(page.locator("#cheersBalanceSection")).to_be_visible()

    page.keyboard.press("Home")
    expect(page.locator("#tabUbToday")).to_be_focused()
    expect(page.locator("#todaySection")).to_be_visible()


def test_copies_the_active_report_text(page: Page):
    page.goto("/")
    upload_report(page)

    copy_button = page.locator('[data-copy-target="todayContent"]')
    copy_button.click()

    expect(copy_button.locator(".copy-label")).to_have_text("Copied")
    expect(copy_button).to_have_class(re.compile("copied"))

    clipboard = page.evaluate("() => navigator.clipboard.readText()")
    assert "INDDay/Cum" in clipboard
    assert "UBDay" in clipboard
