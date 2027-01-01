import pytest
from playwright.sync_api import BrowserContext, Page, Playwright, expect

from helpers import upload_report


@pytest.fixture
def browser_context_args(browser_context_args, playwright: Playwright):
    """Run this file as a Pixel 7."""
    device = dict(playwright.devices["Pixel 7"])
    device.pop("default_browser_type")
    return {**browser_context_args, **device}


def test_serves_a_standalone_launch_manifest_with_android_icons(page: Page):
    page.goto("/")

    manifest_url = page.locator('link[rel="manifest"]').evaluate("link => link.href")
    response = page.request.get(manifest_url)
    assert response.ok
    assert "application/manifest+json" in response.headers["content-type"]

    manifest = response.json()
    expected = {"name": "DaySale", "start_url": "/", "scope": "/", "display": "standalone"}
    assert {key: manifest.get(key) for key in expected} == expected

    icons = page.evaluate(
        """async icons => Promise.all(icons.map(async icon => {
            const image = new Image();
            image.src = icon.src;
            await image.decode();
            return `${icon.purpose} ${image.naturalWidth}x${image.naturalHeight}`;
        }))""",
        manifest["icons"],
    )
    assert {"any 192x192", "any 512x512", "maskable 512x512"} <= set(icons)


def test_launches_offline_and_can_upload_again_after_reconnecting(page: Page, context: BrowserContext):
    page.goto("/")
    page.wait_for_function("() => Boolean(navigator.serviceWorker.controller)")

    context.set_offline(True)
    page.reload()
    expect(page.get_by_role("heading", name="DaySale is offline")).to_be_visible()

    context.set_offline(False)
    page.get_by_role("link", name="Try again").click()
    upload_report(page)
