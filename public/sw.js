const OFFLINE_CACHE_PREFIX = 'daysale-offline-';
const OFFLINE_CACHE = `${OFFLINE_CACHE_PREFIX}v1`;
const OFFLINE_PAGE = '/offline.html';

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(OFFLINE_CACHE)
            .then(cache => cache.add(new Request(OFFLINE_PAGE, { cache: 'reload' })))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', event => {
    event.waitUntil((async () => {
        const names = await caches.keys();
        await Promise.all(names
            .filter(name => name.startsWith(OFFLINE_CACHE_PREFIX) && name !== OFFLINE_CACHE)
            .map(name => caches.delete(name)));
        await self.clients.claim();
    })());
});

self.addEventListener('fetch', event => {
    const { request } = event;
    if (request.method !== 'GET' || request.mode !== 'navigate') {
        return;
    }

    const url = new URL(request.url);
    if (url.origin !== self.location.origin || !['/', '/index.html'].includes(url.pathname)) {
        return;
    }

    event.respondWith(fetch(request).catch(async () => {
        const offlinePage = await caches.match(OFFLINE_PAGE, { cacheName: OFFLINE_CACHE });
        return offlinePage || Response.error();
    }));
});
