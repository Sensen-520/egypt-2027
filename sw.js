// Offline cache for the Egypt trip site
var VER = '1dc3ebed';
var CORE = ["./", "index.html", "flights.html", "weather.html", "d0104.html", "d0105.html", "d0106.html", "d0107.html", "d0109.html", "d0110.html", "d0111.html", "d0112.html", "d0113.html", "d0114.html", "d0115.html", "d0118.html", "d0120.html", "d0121.html", "hotels.html", "budget.html", "tips.html", "souvenirs.html", "arabic.html", "symbols.html", "gods.html", "style.css", "app.js", "icon.png", "manifest.webmanifest", "search.json", "evolution.jpg", "djoser.jpg", "red.jpg", "bent.jpg", "black.jpg", "crystal.jpg", "white.jpg"];
var IMGS = ["https://thumb.wikimedia.org/wikipedia/commons/thumb/0/02/White_Desert%2C_Farafra_depression%2C_Egypt.jpg/1280px-White_Desert%2C_Farafra_depression%2C_Egypt.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/04/Grand_Egyptian_Museum_2025.jpg/1280px-Grand_Egyptian_Museum_2025.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/06/Tomb_of_Mehu%2C_chief_justice_and_vizier_of_King_Teti%2C_6th_dynasty%2C_ca_2345-2323_BCE%3B_Saqqara_%2883%29.jpg/1280px-Tomb_of_Mehu%2C_chief_justice_and_vizier_of_King_Teti%2C_6th_dynasty%2C_ca_2345-2323_BCE%3B_Saqqara_%2883%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/09/Crystal_Mountain%2C_White_Desert%2C_Egypt_42.jpg/1280px-Crystal_Mountain%2C_White_Desert%2C_Egypt_42.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0e/In_ther_pyramid_of_Teti_1.jpg/1280px-In_ther_pyramid_of_Teti_1.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/12/Tomb_of_Queen_Meresankh_III%2C_wife_of_Khafra%2C_4th_dynasty%2C_ca._2640_BCE%3B_Giza_%2860%29.jpg/1280px-Tomb_of_Queen_Meresankh_III%2C_wife_of_Khafra%2C_4th_dynasty%2C_ca._2640_BCE%3B_Giza_%2860%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/16/White_Desert%2C_Rock_formations_in_desert_landscape%2C_Egypt.jpg/1280px-White_Desert%2C_Rock_formations_in_desert_landscape%2C_Egypt.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/19/In_Mastaba_of_Mereruka_2.jpg/1280px-In_Mastaba_of_Mereruka_2.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/22/By_ovedc_-_Mastaba_of_Mereruka_-19.jpg/1280px-By_ovedc_-_Mastaba_of_Mereruka_-19.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/26/White_Desert%2C_Stark_desert_landscape%2C_Rock_formations%2C_Egypt.jpg/1280px-White_Desert%2C_Stark_desert_landscape%2C_Rock_formations%2C_Egypt.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/31/Bent_Pyramid_featuring_the_original_polished_limestone_outer_casing_that_the_pyramids_used_to_have_%2814616487960%29.jpg/1280px-Bent_Pyramid_featuring_the_original_polished_limestone_outer_casing_that_the_pyramids_used_to_have_%2814616487960%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/35/Mask_of_Tutankhamun_in_2025.jpg/1280px-Mask_of_Tutankhamun_in_2025.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3c/Hanging_Church%2C_Old_Cairo%2C_Egypt3.jpg/1280px-Hanging_Church%2C_Old_Cairo%2C_Egypt3.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3e/Pyramid_of_Djoser_2010.jpg/1280px-Pyramid_of_Djoser_2010.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4e/Great_Sphinx_of_Giza_%282%29.jpg/1280px-Great_Sphinx_of_Giza_%282%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4f/Saqqara%2C_Pyramid_of_Djoser%2C_Ancient_Egypt.jpg/1280px-Saqqara%2C_Pyramid_of_Djoser%2C_Ancient_Egypt.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/50/Inside_the_Tomb_of_Meresankh_III.jpg/1280px-Inside_the_Tomb_of_Meresankh_III.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/59/Grand_Egyptian_Museum_Grand_Staircase.jpg/1280px-Grand_Egyptian_Museum_Grand_Staircase.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7c/Samaan_monastery.jpg/1280px-Samaan_monastery.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/88/Black_Desert%2C_Egypt_06.jpg/1280px-Black_Desert%2C_Egypt_06.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/94/The_pyramid_of_Teti_5.jpg/1280px-The_pyramid_of_Teti_5.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9f/Red_Pyramid_at_Dahshur.jpg/1280px-Red_Pyramid_at_Dahshur.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a3/Black_Desert%2C_Egypt_12.jpg/1280px-Black_Desert%2C_Egypt_12.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Tomb_of_Mehu%2C_chief_justice_and_vizier_of_King_Teti%2C_6th_dynasty%2C_ca_2345-2323_BCE%3B_Saqqara_%2887%29.jpg/1280px-Tomb_of_Mehu%2C_chief_justice_and_vizier_of_King_Teti%2C_6th_dynasty%2C_ca_2345-2323_BCE%3B_Saqqara_%2887%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/af/All_Gizah_Pyramids.jpg/1280px-All_Gizah_Pyramids.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/af/Bent_Pyramid_of_Snofru.jpg/1280px-Bent_Pyramid_of_Snofru.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b5/Statue_of_Ramesses_II_at_the_Grand_Egyptian_Museum.jpg/1280px-Statue_of_Ramesses_II_at_the_Grand_Egyptian_Museum.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b6/Manshiyat_naser-Garbage_City%2C_Cairo%2C_Egypt1.jpg/1280px-Manshiyat_naser-Garbage_City%2C_Cairo%2C_Egypt1.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b9/Wall_of_cuboid_blocks%2C_Valley_Temple_of_Khafre.jpg/1280px-Wall_of_cuboid_blocks%2C_Valley_Temple_of_Khafre.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/bc/Pyramid_Texts_in_Unas%E2%80%99_Pyramid_2017.jpg/1280px-Pyramid_Texts_in_Unas%E2%80%99_Pyramid_2017.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c6/Dahshur%2C_Red_Pyramid_%286201580430%29.jpg/1280px-Dahshur%2C_Red_Pyramid_%286201580430%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c8/Saint_Samaan_Church.jpg/1280px-Saint_Samaan_Church.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/ce/Great_Sphinx_%28%D8%A3%D8%A8%D9%88_%D8%A7%D9%84%D9%87%D9%88%D9%84%29.jpg/1280px-Great_Sphinx_%28%D8%A3%D8%A8%D9%88_%D8%A7%D9%84%D9%87%D9%88%D9%84%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d8/Apis_Sarcophagus_of_Khabash.jpg/1280px-Apis_Sarcophagus_of_Khabash.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d8/By_ovedc_-_Mastaba_of_Mereruka_-10.jpg/1280px-By_ovedc_-_Mastaba_of_Mereruka_-10.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f3/Crystal_Mountain%2C_White_Desert%2C_Egypt_03.jpg/1280px-Crystal_Mountain%2C_White_Desert%2C_Egypt_03.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f7/Tomb_of_Mehu%2C_chief_justice_and_vizier_of_King_Teti%2C_6th_dynasty%2C_ca_2345-2323_BCE%3B_Saqqara_%2868%29.jpg/1280px-Tomb_of_Mehu%2C_chief_justice_and_vizier_of_King_Teti%2C_6th_dynasty%2C_ca_2345-2323_BCE%3B_Saqqara_%2868%29.jpg", "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f8/Saqqara_-_Pyramid_of_Djoser_complex_-_Heb-sed_Court_-_chapel.JPG/1280px-Saqqara_-_Pyramid_of_Djoser_complex_-_Heb-sed_Court_-_chapel.JPG", "https://upload.wikimedia.org/wikipedia/commons/5/56/Stones_piled_on_a_sacrophagus_in_the_Serapeum_of_Saqqara.png", "https://upload.wikimedia.org/wikipedia/commons/8/88/Abu_Simbel_temple%2Cfour_statues_of_divinities_in_sanctuary.jpg", "https://upload.wikimedia.org/wikipedia/commons/a/af/Aswan%2C_Elephantine%2C_felucca%2C_Egypt%2C_Oct_2004.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/0/04/Karnak_temple_complex_4.jpg/1280px-Karnak_temple_complex_4.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0f/Pylons_and_obelisk_Luxor_temple.JPG/1280px-Pylons_and_obelisk_Luxor_temple.JPG", "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Corridor_of_Sphinxes_leading_to_the_first_pylon_Karnak_Temple_Complex_%2814230699633%29.jpg/1280px-Corridor_of_Sphinxes_leading_to_the_first_pylon_Karnak_Temple_Complex_%2814230699633%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Khan_el-Khalili%2C_Cairo_Egypt_-_panoramio_%287%29.jpg/1280px-Khan_el-Khalili%2C_Cairo_Egypt_-_panoramio_%287%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/The_great_temple_of_Abu_simbel..JPG/1280px-The_great_temple_of_Abu_simbel..JPG", "https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/Balloon_over_Luxor_-_Egypt_denoised.jpg/1280px-Balloon_over_Luxor_-_Egypt_denoised.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Templo_funerario_de_Hatshepsut%2C_Valle_de_las_Reyes%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_118.jpg/1280px-Templo_funerario_de_Hatshepsut%2C_Valle_de_las_Reyes%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_118.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/5/54/Temple_of_Isis%2C_Philae_Temple_Complex%2C_Agilkia_Island%2C_Aswan%2C_AG%2C_EGY_%2848026984847%29.jpg/1280px-Temple_of_Isis%2C_Philae_Temple_Complex%2C_Agilkia_Island%2C_Aswan%2C_AG%2C_EGY_%2848026984847%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5d/Thebes%2C_Luxor%2C_Egypt%2C_Valley_of_the_Kings_from_above.jpg/1280px-Thebes%2C_Luxor%2C_Egypt%2C_Valley_of_the_Kings_from_above.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/6/63/Nubian_House%2C_Nagaa_Suhayl_Gharb%2C_AG%2C_EGY_%2848026552943%29.jpg/1280px-Nubian_House%2C_Nagaa_Suhayl_Gharb%2C_AG%2C_EGY_%2848026552943%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/6/68/Luxor_Temple_at_night%2C_Luxor%2C_Egypt.jpg/1280px-Luxor_Temple_at_night%2C_Luxor%2C_Egypt.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6f/The_tomb_of_Seti_I_%28KV17%29_1.jpg/1280px-The_tomb_of_Seti_I_%28KV17%29_1.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/8/81/The_Kiosk_of_Trajan%2C_Philae%2C_Egypt_%2852417691633%29.jpg/1280px-The_Kiosk_of_Trajan%2C_Philae%2C_Egypt_%2852417691633%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/8/85/Tutankhamun_KV62_burial_chamber_procession.jpg/1280px-Tutankhamun_KV62_burial_chamber_procession.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/8/88/KV11_Tomb_of_Ramses_III_DSCF2941.jpg/1280px-KV11_Tomb_of_Ramses_III_DSCF2941.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Templo_de_Nefertari%2C_Abu_Simbel%2C_Egipto%2C_2022-04-02%2C_DD_128-130_HDR.jpg/1280px-Templo_de_Nefertari%2C_Abu_Simbel%2C_Egipto%2C_2022-04-02%2C_DD_128-130_HDR.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/9/96/Nubian_House%2C_Nagaa_Suhayl_Gharb%2C_AG%2C_EGY_%2848026709012%29.jpg/1280px-Nubian_House%2C_Nagaa_Suhayl_Gharb%2C_AG%2C_EGY_%2848026709012%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a1/Colosos_de_Memn%C3%B3n%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_132.jpg/1280px-Colosos_de_Memn%C3%B3n%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_132.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Tumba_de_Rams%C3%A9s_V_y_de_Rams%C3%A9s_VI%2C_Valle_de_las_Reyes%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_48.jpg/1280px-Tumba_de_Rams%C3%A9s_V_y_de_Rams%C3%A9s_VI%2C_Valle_de_las_Reyes%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_48.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a7/Bab_al-badistan.JPG/1280px-Bab_al-badistan.JPG", "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b7/Cairo_FishawyCaf%C3%A91_byDanielCsorfoly.JPG/1280px-Cairo_FishawyCaf%C3%A91_byDanielCsorfoly.JPG", "https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/Templo_de_Karnak%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_146.jpg/1280px-Templo_de_Karnak%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_146.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c9/Templo_de_Karnak%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_168.jpg/1280px-Templo_de_Karnak%2C_Luxor%2C_Egipto%2C_2022-04-03%2C_DD_168.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dc/Temple_of_Isis_in_Philae.jpg/1280px-Temple_of_Isis_in_Philae.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dc/The_Khan_el-Khalili_market_in_Cairo%2C_Egypt_%282743501345%29.jpg/1280px-The_Khan_el-Khalili_market_in_Cairo%2C_Egypt_%282743501345%29.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e6/Abu_Simbel%2C_fa%C3%A7ade_of_the_Great_Temple_%286201194723%29.jpg/1280px-Abu_Simbel%2C_fa%C3%A7ade_of_the_Great_Temple_%286201194723%29.jpg"];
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
  if (url.hostname.indexOf('wikimedia.org') >= 0 || url.hostname === 'cdnjs.cloudflare.com' || url.hostname.indexOf('fonts.') === 0 || req.destination === 'image') {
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
  if (!e.data || e.data.type !== 'saveAll') return;
  var client = e.source, ok = 0, fail = 0, total = CORE.length + IMGS.length + LIBS.length;
  function tick(done) { client.postMessage({ type: 'saveProgress', ok: ok, fail: fail, total: total, done: done }); }
  function grab(cacheName, url, opts) {
    return caches.open(cacheName).then(function (c) {
      return fetch(new Request(url, opts || {})).then(function (res) {
        if (res.ok || res.type === 'opaque') { ok++; return c.put(url, res); }
        fail++;
      });
    }).catch(function () { fail++; }).then(function () { if ((ok + fail) % 5 === 0) tick(false); });
  }
  var jobs = CORE.map(function (u) { return grab(PAGES_CACHE, u, { cache: 'reload' }); })
    .concat(LIBS.map(function (u) { return grab(MEDIA, u, { mode: 'cors' }); }))
    .concat(IMGS.map(function (u) { return grab(MEDIA, u, { mode: 'no-cors' }); }));
  e.waitUntil(Promise.all(jobs).then(function () { tick(true); }));
});
