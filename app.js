(function () {
  'use strict';
  // ---------- offline (service worker)
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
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
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18, attribution: '© OpenStreetMap'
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
        now.innerHTML = '<div class="now-card"><p class="now-k">距離出發（1/4 18:40 桃園起飛）還有</p>' +
          '<div class="count"><div><b>' + d + '</b><span>天</span></div><div><b>' + h + '</b><span>時</span></div><div><b>' + m + '</b><span>分</span></div><div><b>' + sec + '</b><span>秒</span></div></div>' +
          '<p style="margin:10px 0 0"><a class="btn" href="d0104.html">先看第一天 ›</a></p></div>';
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

  // ---------- save everything for offline
  var btn = document.getElementById('saveAll'), msg = document.getElementById('saveMsg');
  if (btn) {
    btn.onclick = function () {
      if (!('serviceWorker' in navigator) || !navigator.serviceWorker.controller) {
        msg.textContent = '這個瀏覽器還沒準備好，重新整理一次頁面再按。';
        return;
      }
      btn.disabled = true; msg.textContent = '存檔中…';
      navigator.serviceWorker.controller.postMessage({ type: 'saveAll' });
    };
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.addEventListener('message', function (e) {
        if (!e.data || e.data.type !== 'saveProgress') return;
        msg.textContent = e.data.done ? ('完成！已存 ' + e.data.ok + ' 個檔案' + (e.data.fail ? '（' + e.data.fail + ' 個失敗，有網路時再按一次）' : '') + '。')
          : ('存檔中… ' + e.data.ok + ' / ' + e.data.total);
        if (e.data.done) btn.disabled = false;
      });
    }
  }
})();
