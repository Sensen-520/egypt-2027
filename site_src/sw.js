// Offline cache for the Egypt trip site
var VER = '__VER__';
var CORE = __CORE__;
var EXTRA = ['hiero.pdf', 'glance.jpg', 'timeline.png', 'souv_price.png', 'food_price.png'];
var IMGS = __IMGS__;
var LIBS = [
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js'
];
var PAGES_CACHE = 'pages-' + VER, MEDIA = 'media-v1', TILES = 'tiles-v2';

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(PAGES_CACHE).then(function (c) {
    return c.addAll(CORE.map(function (u) { return new Request(u, { cache: 'reload' }); })).then(function () {
      return Promise.all(LIBS.map(function (u) { return c.add(new Request(u, { mode: 'cors' })).catch(function () {}); }));
    });
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf('pages-') === 0 && k !== PAGES_CACHE; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function cacheFirst(req, name) {
  return caches.match(req).then(function (hit) {
    if (hit) return hit;
    return fetch(req).then(function (res) {
      if (res && (res.ok || res.type === 'opaque')) {
        var copy = res.clone();
        caches.open(name).then(function (c) { c.put(req, copy); });
      }
      return res;
    });
  });
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.hostname.indexOf('basemaps.cartocdn.com') >= 0) {
    e.respondWith(cacheFirst(req, TILES).catch(function () { return new Response('', { status: 504 }); }));
    return;
  }
  if (url.hostname.indexOf('open-meteo.com') >= 0) return;
  if (url.hostname.indexOf('wikimedia.org') >= 0 || url.hostname === 'cdnjs.cloudflare.com' || url.hostname.indexOf('fonts.') === 0 || (req.destination === 'image' && url.origin !== self.location.origin)) {
    e.respondWith(cacheFirst(req, MEDIA));
    return;
  }
  if (url.origin === self.location.origin) {
    // pages: network first so updates show, fall back to cache offline
    e.respondWith(fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' }).then(function (res) {
      var copy = res.clone();
      caches.open(PAGES_CACHE).then(function (c) { c.put(req, copy); });
      return res;
    }).catch(function () {
      return caches.match(req, { ignoreSearch: true }).then(function (hit) { return hit || caches.match('index.html'); });
    }));
  }
});

self.addEventListener('message', function (e) {
  if (!e.data) return;
  var client = e.source;
  if (e.data.type === 'ver') { client.postMessage({ type: 'ver', ver: VER }); return; }
  if (e.data.type !== 'saveAll') return;
  var LOCAL = CORE.concat(EXTRA), ok = 0, fail = 0, gone = 0, total = LOCAL.length + IMGS.length + LIBS.length;
  function tick(done) { client.postMessage({ type: 'saveProgress', ok: ok, fail: fail, total: total, gone: gone, ver: VER, done: done }); }
  function grab(cacheName, url, opts, keep) {
    return caches.open(cacheName).then(function (c) {
      return (keep ? c.match(url) : Promise.resolve(null)).then(function (hit) {
        if (hit) { ok++; return; }
        return fetch(new Request(url, opts || {})).then(function (res) {
          if (res.ok || res.type === 'opaque') return c.put(url, res).then(function () { ok++; });
          fail++;
        });
      });
    }).catch(function () { fail++; }).then(function () { if ((ok + fail) % 5 === 0) tick(false); });
  }
  // drop what the current version no longer uses; only called when every new file is safely stored
  function prune() {
    function sweep(name, used) {
      return caches.open(name).then(function (c) {
        return c.keys().then(function (reqs) {
          return Promise.all(reqs.map(function (r) {
            if (used(new URL(r.url), r.url)) return;
            return c.delete(r).then(function (d) { if (d) gone++; });
          }));
        });
      });
    }
    var here = {}, media = {};
    LOCAL.forEach(function (u) { here[new URL(u, self.location.href).pathname] = 1; });
    IMGS.concat(LIBS).forEach(function (u) { media[new URL(u).href] = 1; });
    return Promise.all([
      sweep(PAGES_CACHE, function (u, href) { return here[u.pathname] || media[href]; }),
      sweep(MEDIA, function (u, href) { return media[href] || u.hostname.indexOf('fonts.') === 0; }),
      caches.keys().then(function (ks) {
        return Promise.all(ks.filter(function (k) { return k.indexOf('pages-') === 0 && k !== PAGES_CACHE; }).map(function (k) { return caches.delete(k); }));
      })
    ]);
  }
  var jobs = LOCAL.map(function (u) { return grab(PAGES_CACHE, u, { cache: 'reload' }); })
    .concat(LIBS.map(function (u) { return grab(MEDIA, u, { mode: 'cors' }, true); }))
    .concat(IMGS.map(function (u) { return grab(MEDIA, u, { mode: 'no-cors' }, true); }));
  e.waitUntil(Promise.all(jobs).then(function () { return fail ? null : prune(); }).catch(function () {}).then(function () { tick(true); }));
});
