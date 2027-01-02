(function () {
  'use strict';
  // ---------- offline (service worker)
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(function () {});
  }

  // ---------- lightbox
  var lb = document.getElementById('lb');
  var lbImg = lb.querySelector('img'), lbCap = lb.querySelector('figcaption');
  var list = [], idx = 0;
  function show(i) {
    idx = (i + list.length) % list.length;
    var im = list[idx];
    lbImg.src = im.src;
    var cap = im.alt || '';
    if (im.dataset.credit) cap += '<small>攝影：<a href="' + im.dataset.page + '" target="_blank" rel="noopener">' + im.dataset.credit + '</a></small>';
    lbCap.innerHTML = cap;
  }
  document.addEventListener('click', function (e) {
    var f = e.target.closest('figure.g, figure.wide');
    if (!f || f.closest('.lb')) return;
    var scope = f.closest('.gallery') || f.parentNode;
    list = Array.prototype.slice.call(scope.querySelectorAll('figure.g img, figure.wide img'));
    show(list.indexOf(f.querySelector('img')));
    lb.hidden = false;
    document.body.style.overflow = 'hidden';
  });
  function close() { lb.hidden = true; document.body.style.overflow = ''; lbImg.src = ''; }
  lb.querySelector('.lb-x').onclick = close;
  lb.querySelector('.lb-p').onclick = function (e) { e.stopPropagation(); show(idx - 1); };
  lb.querySelector('.lb-n').onclick = function (e) { e.stopPropagation(); show(idx + 1); };
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  var sx = null;
  lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) {
    if (sx === null) return;
    var dx = e.changedTouches[0].clientX - sx; sx = null;
    if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1));
  });
  document.addEventListener('keydown', function (e) {
    if (lb.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
  });

  // ---------- maps
  function initMaps() {
    var boxes = document.querySelectorAll('.map[data-pts]');
    if (!boxes.length) return;
    if (!window.L) { setTimeout(initMaps, 200); return; }
    boxes.forEach(function (el) {
      var pts = JSON.parse(el.dataset.pts);
      var map = L.map(el, { scrollWheelZoom: false, tap: true });
      L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        maxZoom: 19, subdomains: 'abcd',
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> © <a href="https://carto.com/attributions">CARTO</a>'
      }).addTo(map);
      var ll = [];
      pts.forEach(function (p, i) {
        var icon = L.divIcon({ className: 'pin', html: String(i + 1) });
        L.marker([p.lat, p.lon], { icon: icon }).addTo(map)
          .bindPopup('<b>' + (i + 1) + '. ' + p.n + '</b><br><a href="' + p.g + '" target="_blank" rel="noopener">在 Google 地圖打開 ›</a>');
        ll.push([p.lat, p.lon]);
      });
      map.fitBounds(ll, { padding: [26, 26] });
    });
  }
  window.addEventListener('load', initMaps);

  // ---------- index: countdown / today
  var now = document.getElementById('now');
  if (now && window.TRIP_DAYS) {
    var DEP = new Date('2027-01-04T18:40:00+08:00');
    var days = window.TRIP_DAYS;
    function cairoDate() {
      return new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    }
    function mark() {
      var today = cairoDate();
      document.querySelectorAll('.dc[data-date]').forEach(function (el) {
        el.classList.toggle('today', el.dataset.date === today);
        el.classList.toggle('past', el.dataset.date < today);
      });
    }
    function render() {
      var t = new Date();
      if (t < DEP) {
        var s = Math.floor((DEP - t) / 1000);
        var d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60), sec = s % 60;
        var p2 = function (n) { return (n < 10 ? '0' : '') + n; };
        now.innerHTML = '<div class="now-card cd"><p class="now-k">DEPARTURE · 1/4 18:40 桃園起飛</p>' +
          '<div class="count"><div class="cd-d"><b>' + d + '</b><span>天</span></div><i></i><div><b>' + p2(h) + '</b><span>時</span></div><i>:</i><div><b>' + p2(m) + '</b><span>分</span></div><i>:</i><div><b>' + p2(sec) + '</b><span>秒</span></div></div>' +
          '<p class="cd-btns"><a class="btn" href="d0104.html">先看第一天 ›</a><a class="btn ghost" href="weather.html">看天氣</a></p></div>';
        return;
      }
      var today = cairoDate();
      var i = days.findIndex(function (x) { return x.d === today; });
      if (i < 0) {
        now.innerHTML = '<div class="now-card"><p class="now-k">旅程結束</p><p class="today-t">平安回家！</p></div>';
        return;
      }
      var x = days[i], nx = days[i + 1];
      var mo = +x.d.slice(5, 7), dd = +x.d.slice(8, 10);
      now.innerHTML = '<div class="now-card"><p class="now-k">今天 ' + mo + '/' + dd + '（' + x.wd + '）・第 ' + (i + 1) + ' 天（開羅時間）</p>' +
        '<p class="today-t">' + x.t + '</p>' +
        (x.p ? '<a class="btn" href="' + x.p + '.html">打開今天的行程 ›</a>' : '<p class="hint">這天的詳細行程還在整理中。</p>') +
        (nx ? '<p class="hint" style="margin-top:12px">明天：' + nx.t + '</p>' : '') + '</div>';
    }
    render(); mark();
    setInterval(render, 1000);
    setInterval(mark, 60000);
  }


  // ---------- weather (Open-Meteo live forecast for every hour, cached for offline)
  (function () {
    var WX = window.WX; if (!WX) return;
    var C = WX.climate, keys = Object.keys(C), KEY = 'wx-fc2', FROM = '2027-01-04', TO = '2027-01-22';
    var data = {}, stamp = 0, busy = false;
    function svg(n) { return '<svg class="ic" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; }
    function sky(c, day) {
      if (c <= 1) return day ? 'noon' : 'moon';
      if (c === 2) return day ? 'pcd' : 'pcn';
      if (c === 3) return 'cloud';
      if (c <= 48) return 'fog';
      if ((c >= 71 && c <= 77) || c === 85 || c === 86) return 'snow';
      return c >= 95 ? 'storm' : 'rain';
    }
    // one phrase for the day, from its hours (the daily code only names the worst hour)
    function word(h) {
      var k = h.map(function (x) { return sky(x[1], 1); });
      if (k.indexOf('storm') >= 0) return '可能有雷雨';
      if (k.indexOf('snow') >= 0) return '可能下雪';
      if (k.indexOf('rain') >= 0) return '可能下雨';
      var day = k.slice(7, 18), n = function (names) { return day.filter(function (x) { return names.indexOf(x) >= 0; }).length / day.length; };
      if (n(['fog']) > 0.4) return '有霧';
      if (n(['cloud']) > 0.6) return '陰天';
      var c = n(['cloud', 'pcd', 'fog']);
      return c > 0.5 ? '多雲' : c > 0.15 ? '晴時多雲' : '晴天';
    }
    // cold blue → turquoise → gold → warm orange
    var STOPS = [[-5, 111, 155, 255], [8, 127, 224, 212], [18, 241, 210, 122], [28, 233, 137, 79]];
    function tint(t) {
      if (t <= STOPS[0][0]) return STOPS[0].slice(1).join(',');
      for (var i = 1; i < STOPS.length; i++) {
        var a = STOPS[i - 1], b = STOPS[i];
        if (t <= b[0]) { var k = (t - a[0]) / (b[0] - a[0]); return [1, 2, 3].map(function (j) { return Math.round(a[j] + (b[j] - a[j]) * k); }).join(','); }
      }
      return STOPS[STOPS.length - 1].slice(1).join(',');
    }
    function md(d) { return (+d.slice(5, 7)) + '/' + (+d.slice(8, 10)); }
    function wd(d) { return '日一二三四五六'.charAt(new Date(d + 'T12:00:00Z').getUTCDay()); }
    function cairo() {
      var p = {};
      new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
        .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
      return { d: p.year + '-' + p.month + '-' + p.day, h: +p.hour + p.minute / 60 };
    }
    // smooth line through the hours that never swings past a real value
    function curve(P) {
      var n = P.length, d = [], m = [], i, s = 'M' + P[0][0].toFixed(1) + ' ' + P[0][1].toFixed(1);
      for (i = 0; i < n - 1; i++) d.push((P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]));
      for (i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]));
      for (i = 0; i < n - 1; i++) {
        var h = (P[i + 1][0] - P[i][0]) / 3;
        s += 'C' + [P[i][0] + h, P[i][1] + m[i] * h, P[i + 1][0] - h, P[i + 1][1] - m[i + 1] * h, P[i + 1][0], P[i + 1][1]].map(function (v) { return v.toFixed(1); }).join(' ');
      }
      return s;
    }
    // the whole day as one picture, labelled every 3 hours; h = null draws the January average, which has no sky icons
    var uid = 0;
    function chart(T, h, now, W) {
      var up = h ? 0 : 32, px = 15, st = (W - px * 2) / 23, top = 62 - up, bot = 116 - up, base = 150 - up, H = 176 - up, id = 'wx' + (++uid), o = '', i;
      var lo = Math.min.apply(null, T), R = Math.max(Math.max.apply(null, T) - lo, 8);
      var X = function (n) { return +(px + st * n).toFixed(1); }, Y = function (t) { return +(bot - (t - lo) / R * (bot - top)).toFixed(1); };
      var line = curve(T.map(function (t, n) { return [X(n), Y(t)]; }));
      o += '<defs><linearGradient id="' + id + 'a" gradientUnits="userSpaceOnUse" x1="' + X(0) + '" x2="' + X(23) + '">' +
        T.map(function (t, n) { return '<stop offset="' + (n / 23).toFixed(3) + '" stop-color="rgb(' + tint(t) + ')"/>'; }).join('') + '</linearGradient>' +
        '<linearGradient id="' + id + 'b" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>' +
        '<mask id="' + id + 'm" maskUnits="userSpaceOnUse" x="0" y="0" width="' + W + '" height="' + H + '"><rect y="' + (top - 4) + '" width="' + W + '" height="' + (base - top + 4) + '" fill="url(#' + id + 'b)"/></mask></defs>' +
        '<path d="' + line + 'L' + X(23) + ' ' + base + 'L' + X(0) + ' ' + base + 'Z" fill="url(#' + id + 'a)" opacity=".38" mask="url(#' + id + 'm)"/>';
      for (i = 0; i < 24; i += 3) o += '<line x1="' + X(i) + '" x2="' + X(i) + '" y1="' + (Y(T[i]) + 5) + '" y2="' + base + '" stroke="rgb(' + tint(T[i]) + ')" stroke-width="1.2" opacity=".55"/>';
      o += '<path d="' + line + '" fill="none" stroke="url(#' + id + 'a)" stroke-width="2.6" stroke-linecap="round"/>';
      for (i = 0; i < 24; i += 3) {
        if (h) {
          var part = h.slice(i, i + 3), wet = part.filter(function (x) { return x[1] >= 51; })[0], p = Math.max.apply(null, part.map(function (x) { return x[2] || 0; }));
          o += '<svg class="ci" x="' + (X(i) - 10) + '" y="2" width="20" height="20" viewBox="0 0 24 24"><use href="#i-' + sky((wet || part[0])[1], part[0][3]) + '"/></svg>' +
            (p >= 20 ? '<text class="cr" x="' + X(i) + '" y="35">' + p + '%</text>' : '');
        }
        o += '<circle cx="' + X(i) + '" cy="' + Y(T[i]) + '" r="3.4" fill="#12152a" stroke="rgb(' + tint(T[i]) + ')" stroke-width="2"/>' +
          '<text class="ct" x="' + X(i) + '" y="' + (Y(T[i]) - 10) + '">' + Math.round(T[i]) + '°</text><text class="ch" x="' + X(i) + '" y="' + (base + 20) + '">' + i + '點</text>';
      }
      if (now >= 0) {
        var n0 = Math.min(now, 23), t0 = at(T, now);
        o += '<line x1="' + X(n0) + '" x2="' + X(n0) + '" y1="' + Y(t0) + '" y2="' + base + '" stroke="#f1d27a" stroke-width="2"/><circle cx="' + X(n0) + '" cy="' + Y(t0) + '" r="5.5" fill="#f1d27a" stroke="#12152a" stroke-width="2"/>';
      }
      o += '<g class="cur" style="display:none"><line y2="' + base + '" stroke="#fff3d6" stroke-width="1.5"/><circle r="5" fill="#fff3d6" stroke="#12152a" stroke-width="2"/></g>';
      var say = [0, 3, 6, 9, 12, 15, 18, 21].map(function (n) { return n + ' 點 ' + Math.round(T[n]) + ' 度'; }).join('，');
      return { T: T, h: h, W: W, px: px, st: st, X: X, Y: Y, html: '<div class="wxv"><svg width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + say + '">' + o + '</svg><div class="wxbub" hidden></div></div>' };
    }
    function at(T, now) { var n = Math.floor(now); return n >= 23 ? T[23] : T[n] + (T[n + 1] - T[n]) * (now - n); }
    function pills(cls, items, on, label) {
      return '<div class="wxp ' + cls + '">' + items.map(function (v) {
        return '<button type="button" data-v="' + v + '" aria-pressed="' + (v === on) + '">' + label(v) + '</button>';
      }).join('') + '</div>';
    }
    function draw(el) {
      var set = el._set || (el._set = JSON.parse(el.dataset.set)), places = Object.keys(set), now = cairo();
      var loc = el._loc || (el._loc = places[0]), days = set[loc];
      var d = days.indexOf(el._day) >= 0 ? el._day : days.indexOf(now.d) >= 0 ? now.d : days.filter(function (x) { return x > now.d; })[0] || days[0];
      var f = data[loc] && data[loc][d], c = C[loc], hi = f ? f.hi : c.hi, lo = f ? f.lo : c.lo, page = el.classList.contains('wx');
      var head = page ? '' : places.length > 1 ? pills('loc', places, loc, function (k) { return C[k].n.split('（')[0]; }) : '<b class="wxn">' + c.n + '</b>';
      var temp = page ? '' : '<span class="wxt"><b>' + Math.round(hi) + '°</b> / <i>' + Math.round(lo) + '°</i></span>';
      var tag = '<em class="wx-tag' + (f ? ' live">即時預報' : '">一月平均') + '</em>';
      var date = days.length > 1 ? '' : '<b class="wxday">' + md(d) + '（' + wd(d) + '）</b>';
      var windAt = f ? f.h.reduce(function (m, x, i) { return x[4] > f.h[m][4] ? i : m; }, 0) : 0;
      var box = el.querySelector('.wx-hrs'), today = d === now.d, T = f ? f.h.map(function (x) { return x[0]; }) : c.h;
      var ch = chart(T, f ? f.h : null, today ? now.h : -1, Math.max(220, box.clientWidth));
      box.innerHTML = (head ? '<div class="wxh">' + head + tag + '</div>' : '') +
        (days.length > 1 ? pills('day', days, d, function (x) { return md(x) + '<small>' + wd(x) + '</small>'; }) : '') +
        '<div class="wxs"><p>' + date + (f ? '<span>' + word(f.h) + '</span>' : '<span>預報還沒出來</span>') + temp + (page ? tag : '') + '</p>' +
        (f ? '<p class="wxr">' + (today ? '<b>現在 ' + Math.round(at(T, now.h)) + '°</b>' : '') + '<span>降雨 ' + (f.p == null ? '–' : f.p + '%') + '</span><span>風最大 ' + Math.round(f.w) + ' km/h（' + windAt + ' 點）</span></p>' : '') + '</div>' + ch.html;
      box.querySelector('.wxv')._g = ch;
      if (page) el.querySelector('.wx-big').innerHTML = '<b>' + Math.round(hi) + '°</b><span>' + Math.round(lo) + '°</span>';
    }
    function render() {
      document.querySelectorAll('.dc-wx[data-loc]').forEach(function (el) {
        var f = data[el.dataset.loc] && data[el.dataset.loc][el.dataset.date];
        if (f) { el.textContent = '預報 ' + Math.round(f.hi) + '° / ' + Math.round(f.lo) + '°'; el.classList.add('live'); }
      });
      document.querySelectorAll('[data-set]').forEach(draw);
      if (!stamp) return;
      var t = new Date(stamp), two = function (n) { return String(n).padStart(2, '0'); };
      document.querySelectorAll('.wx-upd').forEach(function (el) {
        el.textContent = '預報更新：' + (t.getMonth() + 1) + '/' + t.getDate() + ' ' + two(t.getHours()) + ':' + two(t.getMinutes()) + (navigator.onLine ? '' : '（離線，這是上次的資料）');
      });
    }
    document.addEventListener('click', function (e) {
      var b = e.target.closest('.wxp button'); if (!b) return;
      var el = b.closest('[data-set]');
      if (b.parentNode.classList.contains('loc')) el._loc = b.dataset.v; else el._day = b.dataset.v;
      draw(el);
    });
    // a finger (or the mouse) on the picture reads that hour
    function read(e) {
      var v = e.target.closest ? e.target.closest('.wxv') : null, g = v && v._g; if (!g) return;
      var i = Math.max(0, Math.min(23, Math.round((e.clientX - v.getBoundingClientRect().left - g.px) / g.st))), x = g.X(i), y = g.Y(g.T[i]), h = g.h && g.h[i];
      var cur = v.querySelector('.cur'), ln = cur.firstChild, dot = cur.lastChild, b = v.querySelector('.wxbub');
      ln.setAttribute('x1', x); ln.setAttribute('x2', x); ln.setAttribute('y1', y); dot.setAttribute('cx', x); dot.setAttribute('cy', y);
      b.innerHTML = '<b>' + i + '點　' + Math.round(g.T[i]) + '°</b>' + (h ? '<span>降雨 ' + (h[2] == null ? '–' : h[2] + '%') + '</span><span>風 ' + h[4] + ' km/h</span>' : '');
      cur.style.display = ''; b.hidden = false;
      b.style.left = Math.max(0, Math.min(g.W - b.offsetWidth, x - b.offsetWidth / 2)) + 'px';
      clearTimeout(v._t); v._t = setTimeout(function () { cur.style.display = 'none'; b.hidden = true; }, 4000);
    }
    document.addEventListener('pointerdown', read);
    document.addEventListener('pointermove', read);
    var wide = window.innerWidth;
    window.addEventListener('resize', function () { if (window.innerWidth !== wide) { wide = window.innerWidth; render(); } });
    function load() {
      if (busy || !navigator.onLine || Date.now() - stamp < 3600 * 1000) return;
      busy = true;
      var all = function (f) { return keys.map(f).join(','); };
      fetch('https://api.open-meteo.com/v1/forecast?latitude=' + all(function (k) { return C[k].lat; }) + '&longitude=' + all(function (k) { return C[k].lon; }) +
        '&elevation=' + all(function (k) { return k === 'sinai' ? 2285 : 'nan'; }) +
        '&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max' +
        '&hourly=temperature_2m,weather_code,precipitation_probability,is_day,wind_speed_10m&forecast_days=16&timezone=Africa%2FCairo')
        .then(function (r) { if (!r.ok) throw r.status; return r.json(); })
        .then(function (arr) {
          (Array.isArray(arr) ? arr : [arr]).forEach(function (res, i) {
            var D = res.daily, H = res.hourly, o = data[keys[i]] = data[keys[i]] || {};   // days already gone keep their last forecast
            D.time.forEach(function (day, j) {
              var hi = D.temperature_2m_max[j], lo = D.temperature_2m_min[j], s = H.time.indexOf(day + 'T00:00');
              if (day < FROM || day > TO || hi == null || lo == null || s < 0) return;
              var T = H.temperature_2m.slice(s, s + 24);
              if (T.length < 24 || T.indexOf(null) >= 0) return;   // the last forecast day can come back half empty
              // far-off days only have a value every few hours and miss the coldest moment: stretch them to the day's own low and high
              var a = Math.min.apply(null, T), b = Math.max.apply(null, T), k = b > a ? (hi - lo) / (b - a) : 1;
              o[day] = { hi: hi, lo: lo, p: D.precipitation_probability_max[j], w: D.wind_speed_10m_max[j], h: T.map(function (v, n) {
                return [Math.round((lo + (v - a) * k) * 10) / 10, H.weather_code[s + n], H.precipitation_probability[s + n], H.is_day[s + n], Math.round(H.wind_speed_10m[s + n])];
              }) };
            });
          });
          stamp = Date.now();
          try { localStorage.setItem(KEY, JSON.stringify({ t: stamp, data: data })); localStorage.removeItem('wx-fc'); } catch (e) {}
          render();
        }).catch(function () {}).then(function () { busy = false; });
    }
    try { var c0 = JSON.parse(localStorage.getItem(KEY) || 'null'); if (c0 && c0.data) { data = c0.data; stamp = c0.t; } } catch (e) {}
    render(); load();
    // a page left open on the phone refreshes when it is looked at again
    document.addEventListener('visibilitychange', function () { if (!document.hidden) { render(); load(); } });
    window.addEventListener('online', load);
  })();

  // ---------- save everything for offline
  var btn = document.getElementById('saveAll'), msg = document.getElementById('saveMsg');
  if (btn) {
    var SW = 'serviceWorker' in navigator ? navigator.serviceWorker : null, busy = false;
    var getS = function () { try { return JSON.parse(localStorage.getItem('saved') || 'null'); } catch (e) { return null; } };
    var setS = function (v) { try { localStorage.setItem('saved', JSON.stringify(v)); } catch (e) {} };
    var two = function (n) { return String(n).padStart(2, '0'); };
    var when = function (t) { var d = new Date(t); return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + two(d.getHours()) + ':' + two(d.getMinutes()); };
    var askVer = function () { if (SW && SW.controller) SW.controller.postMessage({ type: 'ver' }); };
    // make sure the newest version is in charge before saving
    var newest = function () {
      return SW.ready.then(function (reg) {
        return reg.update().then(function () {
          if (!reg.installing && !reg.waiting) return;
          return new Promise(function (go) {
            var t = setTimeout(go, 90000);
            SW.addEventListener('controllerchange', function () { clearTimeout(t); go(); }, { once: true });
          });
        });
      });
    };
    btn.onclick = function () {
      if (!SW) { msg.textContent = '這個瀏覽器不支援離線儲存，請改用 Safari 或 Chrome。'; return; }
      if (!navigator.onLine) { msg.textContent = '現在沒有網路。手機裡已存的內容還在，連上網路再按。'; return; }
      busy = true; btn.disabled = true; msg.textContent = '檢查有沒有新版本…';
      newest().catch(function () { return 'x'; }).then(function (bad) {
        if (bad || !SW.controller) {
          busy = false; btn.disabled = false;
          msg.textContent = bad ? '連不上網站，手機裡已存的內容沒有動。等一下再按一次。' : '還沒準備好，重新整理一次頁面再按。';
          return;
        }
        msg.textContent = '下載中…';
        SW.controller.postMessage({ type: 'saveAll' });
      });
    };
    if (SW) {
      SW.addEventListener('message', function (e) {
        var d = e.data; if (!d) return;
        if (d.type === 'ver' && !busy) {
          var s = getS();
          if (!s) return;
          msg.textContent = s.ver === d.ver ? '手機裡已經是最新版（' + when(s.t) + ' 存的）。' : '網站有更新，手機裡是 ' + when(s.t) + ' 存的舊版，按一下更新。';
        }
        if (d.type !== 'saveProgress') return;
        if (!d.done) { msg.textContent = '下載中… ' + d.ok + ' / ' + d.total; return; }
        busy = false; btn.disabled = false;
        if (d.fail) { msg.textContent = '還有 ' + d.fail + ' 個檔案沒下載到，舊的先保留沒刪。有網路時再按一次。'; return; }
        setS({ ver: d.ver, t: Date.now() });
        msg.textContent = '完成！手機裡是最新版，共 ' + d.ok + ' 個檔案' + (d.gone ? '，已刪掉 ' + d.gone + ' 個舊檔案' : '') + '。';
      });
      SW.addEventListener('controllerchange', askVer);
      SW.ready.then(askVer);
    }
  }
})();

// ---------- open the section a link points to (#id), used by search results
(function () {
  function reveal() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    if (document.body.dataset.page === 'd0112' && !document.getElementById(id) && /^(t[a-m]|k)/.test(id)) { location.replace('valley.html#' + id); return; }
    var el = document.getElementById(id);
    if (!el) return;
    if (el.tagName === 'DETAILS') el.open = true;
    var p = el.parentElement;
    while (p) { if (p.tagName === 'DETAILS') p.open = true; p = p.parentElement; }
    setTimeout(function () {
      var off = 70, card = el.closest && el.closest('details.card[open]');
      if (card && card !== el) { var sm = card.querySelector(':scope>summary'); if (sm) off = 54 + sm.offsetHeight + 16; }
      var tgt = (el.tagName === 'SPAN' && !el.textContent.trim() && el.parentElement) ? el.parentElement : el;
      var y = tgt.getBoundingClientRect().top + window.scrollY - off;
      window.scrollTo({ top: y, behavior: 'smooth' });
      // 上面的圖載入後位置可能會跑掉，再對準一次；自己滑動過就不動
      var moved = false, stop = function () { moved = true; };
      ['wheel', 'touchstart', 'keydown'].forEach(function (n) { window.addEventListener(n, stop, { once: true, passive: true }); });
      [900, 1800, 3000].forEach(function (ms) {
        setTimeout(function () {
          var d = tgt.getBoundingClientRect().top - off;
          if (!moved && Math.abs(d) > 24) window.scrollTo({ top: d + window.scrollY, behavior: 'smooth' });
        }, ms);
      });
      tgt.classList.add('flash');
      setTimeout(function () { tgt.classList.remove('flash'); }, 2200);
    }, 60);
  }
  window.addEventListener('hashchange', reveal);
  window.addEventListener('load', reveal);
})();

// ---------- site search
(function () {
  var box = document.getElementById('srch'), q = document.getElementById('srch-q'), res = document.getElementById('srch-r');
  if (!box) return;
  var data = null, loading = null;
  function load() {
    if (data) return Promise.resolve(data);
    if (!loading) loading = fetch('search.json').then(function (r) { return r.json(); }).then(function (d) { data = d; return d; });
    return loading;
  }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function snippet(x, terms) {
    var low = x.toLowerCase(), pos = -1;
    for (var i = 0; i < terms.length; i++) { var p = low.indexOf(terms[i]); if (p >= 0 && (pos < 0 || p < pos)) pos = p; }
    var start = Math.max(0, pos - 24), s = x.slice(start, start + 90);
    s = esc(s);
    terms.forEach(function (t) {
      if (!t) return;
      s = s.replace(new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi'), function (m) { return '<mark>' + m + '</mark>'; });
    });
    return (start > 0 ? '…' : '') + s + (start + 90 < x.length ? '…' : '');
  }
  function run() {
    var v = q.value.trim().toLowerCase();
    if (!v) { res.innerHTML = '<p class="srch-hint">輸入關鍵字，例如：小費、廁所、聖甲蟲、駱駝、落地簽、行李</p>'; return; }
    load().then(function (d) {
      var terms = v.split(/\s+/).filter(Boolean), hits = [];
      d.forEach(function (e) {
        var t = e.t.toLowerCase(), x = e.x.toLowerCase(), score = 0;
        for (var i = 0; i < terms.length; i++) {
          var inT = t.indexOf(terms[i]) >= 0, inX = x.indexOf(terms[i]) >= 0;
          if (!inT && !inX) return;
          score += inT ? 10 : 1;
        }
        hits.push({ e: e, s: score });
      });
      hits.sort(function (a, b) { return b.s - a.s; });
      if (!hits.length) { res.innerHTML = '<p class="srch-hint">找不到「' + esc(v) + '」，換個說法試試。</p>'; return; }
      res.innerHTML = '<p class="srch-n">找到 ' + hits.length + ' 筆</p>' + hits.slice(0, 40).map(function (h) {
        var e = h.e;
        return '<a class="srch-item" href="' + e.p + '.html' + (e.a ? '#' + e.a : '') + '"><span class="srch-p">' + esc(e.l) + '</span><b>' + esc(e.t) + '</b><span class="srch-x2">' + snippet(e.x, terms) + '</span></a>';
      }).join('');
    }).catch(function () { res.innerHTML = '<p class="srch-hint">搜尋資料還沒載入，連上網路後再試一次。</p>'; });
  }
  var timer;
  q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
  res.addEventListener('click', function (e) {
    var a = e.target.closest('a.srch-item');
    if (!a) return;
    var url = new URL(a.href);
    if (url.pathname === location.pathname) { e.preventDefault(); closeSearch(); location.hash = url.hash; if (url.hash === location.hash) window.dispatchEvent(new HashChangeEvent('hashchange')); }
  });
  window.openSearch = function () { box.hidden = false; document.body.style.overflow = 'hidden'; load(); run(); setTimeout(function () { q.focus(); }, 30); };
  window.closeSearch = function () { box.hidden = true; document.body.style.overflow = ''; };
  box.addEventListener('click', function (e) { if (e.target === box) closeSearch(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !box.hidden) closeSearch(); });
})();

// ---------- Arabic pronunciation (device speech, works offline)
(function () {
  if (!document.querySelector('.say')) return;
  var synth = window.speechSynthesis, voice = null;
  function pick() {
    if (!synth) return;
    var vs = synth.getVoices();
    voice = vs.find(function (v) { return /^ar[-_]EG/i.test(v.lang); }) || vs.find(function (v) { return /^ar/i.test(v.lang); }) || null;
  }
  if (synth) { pick(); synth.onvoiceschanged = pick; }
  function toast(msg) {
    var t = document.createElement('div'); t.className = 'toast'; t.textContent = msg; document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 4200);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.say');
    if (!b) return;
    e.preventDefault();
    if (!synth) { toast('這個瀏覽器不支援語音播放'); return; }
    pick();
    synth.cancel();
    var u = new SpeechSynthesisUtterance(b.dataset.ar);
    u.lang = voice ? voice.lang : 'ar-EG';
    if (voice) u.voice = voice;
    u.rate = 0.8;
    b.classList.add('playing');
    u.onend = u.onerror = function () { b.classList.remove('playing'); };
    synth.speak(u);
    if (!voice) toast('如果沒有聲音：iPhone 到「設定 → 輔助使用 → 朗讀內容 → 聲音」下載阿拉伯語；Android 到文字轉語音設定安裝阿拉伯語');
  });
})();

// ---------- "收起" button at the bottom of every open card, so long cards can be closed without scrolling back up
(function () {
  document.querySelectorAll('details.card,details.kvsub').forEach(function (d) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'card-close'; b.textContent = '收起 ▲';
    b.addEventListener('click', function () {
      d.open = false;
      var s = d.querySelector('summary');
      var y = (s || d).getBoundingClientRect().top + window.scrollY - 70;
      if (y < window.scrollY) window.scrollTo({ top: y, behavior: 'smooth' });
    });
    d.appendChild(b);
  });
})();

// ---------- 回目錄時回到剛才滑到的位置：從目錄點進某一頁前記住位置，按左上「目錄」回來時捲回原處
(function () {
  if (document.body.dataset.page !== 'index') return;
  var KEY = 'idxPos';
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (!/^[\w-]+\.html/.test(href)) return;
    var fold = document.querySelector('.days-fold');
    try { sessionStorage.setItem(KEY, JSON.stringify({ pid: href.split('.')[0], y: window.scrollY, open: !!(fold && fold.open), inList: !!(fold && fold.contains(a)) })); } catch (err) {}
  }, true);
  var m = location.hash.match(/^#from-([\w-]+)$/);
  if (!m) return;
  var pid = m[1];
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  history.replaceState(null, '', location.pathname + location.search);
  function go() {
    var saved = null;
    try { saved = JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (err) {}
    var fold = document.querySelector('.days-fold');
    var inFold = fold && fold.querySelector('[data-pid="' + pid + '"]');
    var fromSaved = saved && saved.pid === pid;
    // came from the daily list (or list was open), or no saved spot and it's a day page: open the list
    if (fold && inFold && (fromSaved ? (saved.open || saved.inList) : true)) fold.open = true;
    var el = (fold && fold.open && inFold) || document.querySelector('.guides [data-pid="' + pid + '"], main [data-pid="' + pid + '"]:not(.tm-src *):not(.tm-card *)');
    if (fromSaved) {
      window.scrollTo(0, saved.y);
    } else if (el) {
      var y = el.getBoundingClientRect().top + window.scrollY - window.innerHeight / 3;
      window.scrollTo(0, Math.max(0, y));
    }
    if (el) {
      el.classList.add('back-hl');
      setTimeout(function () { el.classList.remove('back-hl'); }, 1600);
    }
  }
  go();
  window.addEventListener('load', function () { setTimeout(go, 60); });
})();

/* ---------- trip overview map (home) ---------- */
(function () {
  var T = window.TM; if (!T) return;
  var map = document.querySelector('.tmap'), card = document.getElementById('tmCard'),
      status = document.getElementById('tmStatus'), strip = document.getElementById('tmStrip');
  var days = T.days, first = days[0].d, last = days[days.length - 1].d;
  function cairoToday() {
    try { return new Date().toLocaleDateString('en-CA', { timeZone: 'Africa/Cairo' }); }
    catch (e) { var t = new Date(Date.now() + 2 * 3600e3); return t.toISOString().slice(0, 10); }
  }
  var today = cairoToday();
  var tq = /[?&]tmtest=([0-9-]{10})/.exec(location.search); if (tq) today = tq[1];
  var phase = today < first ? 'before' : today > last ? 'after' : 'during';
  var view = phase === 'during' ? today : phase === 'after' ? last : null;
  function md(d) { return (+d.slice(5, 7)) + '/' + (+d.slice(8, 10)); }
  function dayOf(d) { for (var i = 0; i < days.length; i++) if (days[i].d === d) return days[i]; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function render() {
    var v = view, done = {}, focus = v ? dayOf(v).f : null;
    map.querySelectorAll('.tm-leg').forEach(function (p) { var d = p.getAttribute('data-d'); if (v && d === v) { done[p.getAttribute('data-a')] = 1; done[p.getAttribute('data-b')] = 1; } p.classList.toggle('done', !!v && d === v); });
    map.querySelectorAll('.tm-pin').forEach(function (b) {
      var k = b.getAttribute('data-k');
      b.classList.toggle('now', k === focus || (!v && k === 'giza'));
      b.classList.toggle('done', !!done[k] && k !== focus);
    });
    strip.querySelectorAll('.tm-day').forEach(function (b) {
      var d = b.getAttribute('data-d');
      b.classList.toggle('on', d === (v || first)); b.classList.toggle('past', !!v && d < v); b.classList.toggle('today', d === today);
    });
    if (phase === 'before') {
      var n = Math.round((Date.parse(first) - Date.parse(today)) / 864e5);
      status.innerHTML = '';
    } else if (phase === 'during') {
      var t = dayOf(today), idx = days.indexOf(t) + 1;
      status.innerHTML = '今天 ' + md(today) + '（第 ' + idx + ' 天）：' + esc(t.t);
    } else status.innerHTML = '旅程結束，歡迎回家！';
  }
  function showDay(d) {
    map.classList.remove('pick'); map.querySelectorAll('.tm-leg.sel').forEach(function (p) { p.classList.remove('sel'); });
    strip.classList.remove('filter', 'folded'); strip.querySelectorAll('.tm-day').forEach(function (b) { b.classList.remove('hit', 'fold'); }); strip.querySelectorAll('.tm-gap').forEach(function (g) { g.remove(); });
    var back = (phase === 'during' && d !== today) ? '<button class="tm-back" type="button">回到今天</button>' : '';
    var row = document.querySelector('.tm-src .dc[data-date="' + d + '"]');
    card.innerHTML = (d === today ? '<p class="tm-c-date"><em>今天</em></p>' : '') + (row ? '<div class="days tm-row">' + row.outerHTML + '</div>' : '') + back;
  }
  function showStop(k) {
    var EXTRA = { '2027-01-08': 'wd', '2027-01-09': 'giza', '2027-01-16': 'sinai', '2027-01-21': 'giza' }, NOSLEEP = {}, SLEEP = { '2027-01-10': 'aswan', '2027-01-15': 'dahab' };
    var s = T.stops[k], list = days.filter(function (x) {
      if (!x.p) return false;
      if (EXTRA[x.d] === k) return true;
      if (x.at === 'top') return false;
      return (SLEEP[x.d] || x.at) === k || x.f === k || EXTRA[x.d] === k;
    });
    var I = function (n) { return '<svg class="ic tm-ri" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; };
    var links = '';
    list.forEach(function (x) {
      var sleep = (SLEEP[x.d] || x.at) === k && !NOSLEEP[x.d];
      links += '<a href="' + x.p + '.html">' + I(sleep ? 'bed' : 'star') + '<b>' + md(x.d) + '<small>週' + x.wd + '</small></b>' + esc(x.t) + '<em>›</em></a>';
    });
    var hit = {}; list.forEach(function (x) { hit[x.d] = 1; });
    // only the routes in and out of this stop light up
    map.classList.add('pick');
    map.querySelectorAll('.tm-leg').forEach(function (p) {
      var on = p.getAttribute('data-a') === k || p.getAttribute('data-b') === k;
      p.classList.toggle('sel', on); p.classList.remove('done');
    });
    strip.classList.add('filter');
    strip.querySelectorAll('.tm-gap').forEach(function (g) { g.remove(); }); strip.classList.remove('folded');
    var firstHit = null, lastHit = null;
    strip.querySelectorAll('.tm-day').forEach(function (b) {
      var h = !!hit[b.getAttribute('data-d')];
      b.classList.toggle('hit', h); b.classList.remove('fold');
      if (h) { if (!firstHit) firstHit = b; lastHit = b; }
    });
    // only when the lit days don't fit on screen (開羅): hide the others, "…" for gaps of 2+ days
    if (firstHit && lastHit.offsetLeft + lastHit.offsetWidth - firstHit.offsetLeft > strip.clientWidth - 24) {
      // a single day between lit days stays (dimmed); longer gaps and the ends fold away
      strip.classList.add('folded');
      var ds = Array.prototype.slice.call(strip.querySelectorAll('.tm-day')), i0 = ds.indexOf(firstHit), i1 = ds.indexOf(lastHit);
      for (var i = i0, run = []; i <= i1; i++) {
        if (ds[i].classList.contains('hit')) {
          if (run.length >= 2) { run.forEach(function (b) { b.classList.add('fold'); }); ds[i].insertAdjacentHTML('beforebegin', '<span class="tm-gap">…</span>'); }
          run = [];
        } else run.push(ds[i]);
      }
    }
    if (firstHit) {
      var mid = (firstHit.offsetLeft + lastHit.offsetLeft + lastHit.offsetWidth) / 2;
      strip.scrollTo({ left: mid - strip.clientWidth / 2, behavior: 'smooth' });
    }
    card.innerHTML = '<h3>' + esc(s.n) + '</h3><p class="tm-c-s">' + esc(s.s) + '</p><div class="tm-links">' + links + '</div>'
      + '<p class="tm-lg">' + I('bed') + '住這裡　' + I('star') + '白天在這裡</p>';
  }
  function intro() { showDay(view || first); }
  var picked = null, pickedDay = null;
  function clearAll() {
    picked = null; pickedDay = null;
    map.classList.remove('pick');
    map.querySelectorAll('.tm-leg').forEach(function (p) { p.classList.remove('sel', 'done'); });
    map.querySelectorAll('.tm-pin').forEach(function (p) { p.classList.remove('now', 'done'); });
    strip.classList.remove('filter', 'folded');
    strip.querySelectorAll('.tm-day').forEach(function (d) { d.classList.remove('hit', 'fold', 'on'); });
    strip.querySelectorAll('.tm-gap').forEach(function (g) { g.remove(); });
    card.innerHTML = '';
  }
  map.addEventListener('click', function (e) {
    var b = e.target.closest('.tm-pin'); if (!b) return;
    if (picked === b.getAttribute('data-k')) { clearAll(); return; }
    picked = b.getAttribute('data-k'); pickedDay = null;
    map.querySelectorAll('.tm-pin').forEach(function (x) { x.classList.remove('now'); });
    b.classList.add('now');
    strip.querySelectorAll('.tm-day').forEach(function (x) { x.classList.remove('on'); });
    showStop(b.getAttribute('data-k'));
  });
  strip.addEventListener('click', function (e) {
    var b = e.target.closest('.tm-day'); if (!b) return;
    if (pickedDay === b.getAttribute('data-d')) { clearAll(); return; }
    picked = null; pickedDay = b.getAttribute('data-d');
    view = pickedDay; render(); showDay(view);
  });
  card.addEventListener('click', function (e) {
    if (e.target.closest('.tm-back')) { view = today; render(); showDay(view); scrollStrip(); }
  });
  function scrollStrip() {
    var on = strip.querySelector('.on') || strip.querySelector('.tm-day');
    if (on) strip.scrollLeft = on.offsetLeft - strip.clientWidth / 2 + on.clientWidth / 2;
  }
  render(); intro(); scrollStrip();
})();

/* ---------- map route draw-in when it scrolls into view ---------- */
(function () {
  var m = document.querySelector('.tmap'); if (!m) return;
  if (!('IntersectionObserver' in window)) { m.classList.add('anim'); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { m.classList.add('anim'); io.disconnect(); } });
  }, { threshold: 0.25 });
  m.classList.add('pre'); io.observe(m);
})();

/* ---------- day timeline: mark what's happening now (Egypt time) ---------- */
(function () {
  var pid = document.body.dataset.page || '';
  var mm = /^d(\d\d)(\d\d)$/.exec(pid); if (!mm) return;
  var tl = document.querySelector('.timeline'); if (!tl) return;
  var date = '2027-' + mm[1] + '-' + mm[2], now;
  var tq = /[?&]tmtest=([0-9-]{10})(?:T(\d\d:\d\d))?/.exec(location.search);
  try {
    var f = new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(new Date());
    var g = {}; f.forEach(function (x) { g[x.type] = x.value; });
    now = { d: g.year + '-' + g.month + '-' + g.day, t: (g.hour === '24' ? '00' : g.hour) + ':' + g.minute };
  } catch (e) { return; }
  if (tq) now = { d: tq[1], t: tq[2] || '12:00' };
  if (now.d !== date) return;
  var rows = tl.querySelectorAll('.tl'), cur = null;
  rows.forEach(function (r) {
    var t = (r.querySelector('.tl-t') || {}).textContent || '';
    var a = /(\d\d:\d\d)/.exec(t); if (!a) return;
    if (a[1] <= now.t) cur = r;
  });
  rows.forEach(function (r) { if (!cur) return; if (r === cur) r.classList.add('is-now'); else if (r.compareDocumentPosition(cur) & 4) r.classList.add('past'); });
  if (cur) cur.querySelector('.tl-b').insertAdjacentHTML('afterbegin', '<em class="tl-now">現在</em>');
  if (cur) { var dt = tl.closest('details'); if (dt) dt.open = true; }
})();

/* map markers: number + name pill, auto side + overlap avoidance */
(function () {
  var maps = document.querySelectorAll('.asimg');
  if (!maps.length) return;
  maps.forEach(function (m) {
    m.querySelectorAll('a.mk').forEach(function (a) {
      var l = a.getAttribute('data-l');
      if (!l) { if (!a.querySelector('b')) { var nb = document.createElement('b'); if (a.classList.contains('stay')) { var sv = a.querySelector('svg'); if (sv) nb.appendChild(sv); } else nb.textContent = a.textContent.trim(); a.textContent = ''; a.appendChild(nb); } return; }
      if (a.classList.contains('stay')) {
        var ic = a.querySelector('svg'); a.textContent = '';
        var b = document.createElement('b'); if (ic) b.appendChild(ic); a.appendChild(b);
      } else {
        var n = a.textContent.trim(); a.textContent = '';
        var b2 = document.createElement('b'); b2.textContent = n; a.appendChild(b2);
      }
      a.classList.add('lb');
      var t = document.createElement('span'); t.className = 't';
      t.innerHTML = l.replace(/</g, '&lt;');
      a.appendChild(t);
    });
  });
  function hit(r, list) { for (var i = 0; i < list.length; i++) { var q = list[i]; if (r.left < q.right + 2 && r.right > q.left - 2 && r.top < q.bottom + 1 && r.bottom > q.top - 1) return true; } return false; }
  function lay(m) {
    var box = m.getBoundingClientRect(); if (!box.width) return;
    var mks = [].slice.call(m.querySelectorAll('a.mk'));
    mks.forEach(function (a) { a.classList.remove('R', 'num'); var t = a.querySelector('.t'); if (t && t.dataset.full) t.textContent = t.dataset.full; });
    var rank = function (a) { return a.classList.contains('stay') ? 0 : a.classList.contains('must') ? 1 : 2; };
    mks.sort(function (x, y) { return rank(x) - rank(y); });
    var placed = [];
    // number seals first, so names never cover a number
    mks.forEach(function (a) { var b = a.querySelector('b'); if (b) placed.push(b.getBoundingClientRect()); });
    m.querySelectorAll('.astag').forEach(function (g) { placed.push(g.getBoundingClientRect()); });
    mks.forEach(function (a) {
      if (!a.querySelector('.t')) return;
      var own = a.querySelector('b').getBoundingClientRect();
      var others = placed.filter(function (q) { return !(q.left === own.left && q.top === own.top); });
      var x = parseFloat(a.style.left) || 0;
      var order = x > 60 ? ['R', ''] : ['', 'R'], ok = false;
      for (var i = 0; i < 2 && !ok; i++) {
        a.classList.toggle('R', order[i] === 'R');
        var r = a.getBoundingClientRect();
        if (r.left >= box.left && r.right <= box.right && r.top >= box.top && r.bottom <= box.bottom && !hit(r, others)) { ok = true; placed.push(r); }
      }
      if (!ok && a.classList.contains('stay')) {
        var tt = a.querySelector('.t'); tt.dataset.full = tt.dataset.full || tt.textContent; tt.textContent = '住';
        for (var j = 0; j < 2 && !ok; j++) {
          a.classList.toggle('R', order[j] === 'R');
          var r2 = a.getBoundingClientRect();
          if (r2.left >= box.left && r2.right <= box.right && !hit(r2, others)) { ok = true; placed.push(r2); }
        }
      }
      if (!ok) { a.classList.remove('R'); a.classList.add('num'); }
    });
  }
  function all() { maps.forEach(lay); }
  window.addEventListener('load', all);
  window.addEventListener('resize', function () { clearTimeout(all.t); all.t = setTimeout(all, 150); });
  document.addEventListener('toggle', function (e) { if (e.target.tagName === 'DETAILS' && e.target.open) e.target.querySelectorAll('.asimg').forEach(lay); }, true);
  maps.forEach(function (m) { var im = m.querySelector('img'); if (im && !im.complete) im.addEventListener('load', function () { lay(m); }); });
  all();
})();
