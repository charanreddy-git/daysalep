const { test, expect, devices } = require('@playwright/test');
const { uploadReport } = require('./helpers');

test.use(devices['Pixel 7']);

test('serves a standalone launch manifest with Android icons', async ({ page, request }) => {
    await page.goto('/');

    const manifestUrl = await page.locator('link[rel="manifest"]').evaluate(link => link.href);
    const response = await request.get(manifestUrl);
    expect(response.ok()).toBe(true);
    expect(response.headers()['content-type']).toContain('application/manifest+json');

    const manifest = await response.json();
    expect(manifest).toMatchObject({
        name: 'DaySale',
        start_url: '/',
        scope: '/',
        display: 'standalone'
    });

    const icons = await page.evaluate(async icons => Promise.all(icons.map(async icon => {
        const image = new Image();
        image.src = icon.src;
        await image.decode();
        return `${icon.purpose} ${image.naturalWidth}x${image.naturalHeight}`;
    })), manifest.icons);
    expect(icons).toEqual(expect.arrayContaining(['any 192x192', 'any 512x512', 'maskable 512x512']));
});

test('launches offline and can upload again after reconnecting', async ({ page, context }) => {
    await page.goto('/');
    await page.waitForFunction(() => Boolean(navigator.serviceWorker.controller));

    await context.setOffline(true);
    await page.reload();
    await expect(page.getByRole('heading', { name: 'DaySale is offline' })).toBeVisible();

    await context.setOffline(false);
    await page.getByRole('link', { name: 'Try again' }).click();
    await uploadReport(page);
});
