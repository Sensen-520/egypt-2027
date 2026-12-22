// 3D terrain fly-in for one stop on the trip map (used for 帝王谷)
import * as THREE from './three.module.min.js';
import { OrbitControls } from './OrbitControls.js';

function loadImg(src) {
  return new Promise(function (ok, bad) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = bad; i.src = src; });
}
function glowTex(c1, c2) {
  var c = document.createElement('canvas'); c.width = c.height = 128;
  var g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, c1); r.addColorStop(0.25, c2); r.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  var t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

export async function open(o) {
  // o: {x, y (map %), name, dt, lt, go, map, height, stops:[{x,y,n}]}
  var box = document.createElement('div');
  box.className = 'v3d';
  box.innerHTML = '<canvas></canvas><div class="v3d-lbl"><i></i><span></span></div>'
    + '<button class="v3d-x" type="button" aria-label="關閉">✕</button>'
    + '<p class="v3d-hint">手指拖曳可以旋轉，兩指可以縮放</p>'
    + '<div class="v3d-card"><p class="tm-c-date"></p><h3></h3><p class="v3d-lt"></p><a class="btn">看景點介紹 ›</a></div>'
    + '<div class="v3d-load">載入 3D 地圖…</div>';
  document.body.appendChild(box);
  document.body.classList.add('v3d-open');
  box.querySelector('.v3d-lbl span').textContent = o.name;
  box.querySelector('.v3d-card .tm-c-date').textContent = o.dt || '';
  box.querySelector('.v3d-card h3').textContent = o.name;
  box.querySelector('.v3d-lt').textContent = o.lt || '';
  box.querySelector('.v3d-card .btn').href = o.go;
  requestAnimationFrame(function () { box.classList.add('on'); });

  var canvas = box.querySelector('canvas');
  var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b0d18);
  scene.fog = new THREE.Fog(0x0b0d18, 120, 260);
  var camera = new THREE.PerspectiveCamera(45, 1, 0.5, 600);

  var imgs = await Promise.all([loadImg(o.map), loadImg(o.height)]);
  var tex = new THREE.Texture(imgs[0]); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.needsUpdate = true;
  var hc = document.createElement('canvas'); hc.width = imgs[1].width; hc.height = imgs[1].height;
  var hg = hc.getContext('2d'); hg.drawImage(imgs[1], 0, 0);
  var hd = hg.getImageData(0, 0, hc.width, hc.height).data;
  var MW = 100, MH = 100 * imgs[0].height / imgs[0].width, HS = 3.2;
  function hAt(u, v) {
    var x = Math.min(hc.width - 1, Math.max(0, Math.round(u * (hc.width - 1))));
    var y = Math.min(hc.height - 1, Math.max(0, Math.round(v * (hc.height - 1))));
    return hd[(y * hc.width + x) * 4] / 255 * HS;
  }
  var geo = new THREE.PlaneGeometry(MW, MH, 220, Math.round(220 * MH / MW));
  var pos = geo.attributes.position, uv = geo.attributes.uv;
  for (var i = 0; i < pos.count; i++) pos.setZ(i, hAt(uv.getX(i), 1 - uv.getY(i)));
  geo.computeVertexNormals();
  var land = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.92, metalness: 0 }));
  land.rotation.x = -Math.PI / 2; scene.add(land);
  // base slab so the edges look like a sand-table
  var slab = new THREE.Mesh(new THREE.BoxGeometry(MW, 3, MH), new THREE.MeshStandardMaterial({ color: 0x2a2116, roughness: 1 }));
  slab.position.y = -1.5; scene.add(slab);

  scene.add(new THREE.HemisphereLight(0xc8d8ff, 0x2a1d10, 1.0));
  var sun = new THREE.DirectionalLight(0xffd7a0, 2.2); sun.position.set(-60, 70, 30); scene.add(sun);

  function wp(px, py, lift) { var u = px / 100, v = py / 100; return new THREE.Vector3((u - .5) * MW, hAt(u, v) + (lift || 0), (v - .5) * MH); }
  var T = wp(o.x, o.y, 0);

  // glowing marker + light beam
  var glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('rgba(255,245,215,1)', 'rgba(241,210,122,.8)'), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
  glow.scale.set(5, 5, 1); glow.position.copy(T).add(new THREE.Vector3(0, 1.2, 0)); scene.add(glow);
  var beam = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.5, 30, 20, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xf1d27a, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  beam.position.copy(T).add(new THREE.Vector3(0, 15, 0)); scene.add(beam);
  // other stops: small gold dots
  var dotTex = glowTex('rgba(255,240,200,1)', 'rgba(212,175,55,.6)');
  (o.stops || []).forEach(function (s) {
    var d = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    d.scale.set(2.6, 2.6, 1); d.position.copy(wp(s.x, s.y, 0.8)); scene.add(d);
  });
  // hot-air balloons floating around the valley
  var balloons = [], cols = [0xd9532b, 0xe8a33a, 0xc23b5a];
  cols.forEach(function (c, i) {
    var g = new THREE.Group();
    var env = new THREE.Mesh(new THREE.SphereGeometry(1.1, 24, 18), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 0.35, roughness: .6 }));
    env.scale.y = 1.25; g.add(env);
    var bk = new THREE.Mesh(new THREE.BoxGeometry(.45, .35, .45), new THREE.MeshStandardMaterial({ color: 0x6b4a2a }));
    bk.position.y = -1.9; g.add(bk);
    var fl = new THREE.PointLight(0xffb060, 6, 8); fl.position.y = -1.2; g.add(fl);
    g.scale.setScalar(0.42); g.userData = { a: i * 2.1, r: 3 + i * 1.6, h: 4 + i * 1.6 };
    scene.add(g); balloons.push(g);
  });

  var controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.enabled = false; controls.target.set(0, 0, 0);
  controls.minDistance = 18; controls.maxDistance = 170; controls.maxPolarAngle = 1.38;

  function size() {
    var w = box.clientWidth, h = box.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  size(); window.addEventListener('resize', size);
  box.querySelector('.v3d-load').remove();

  var P0 = new THREE.Vector3(0, 175, 95), L0 = new THREE.Vector3(0, 0, -5);
  var P1 = T.clone().add(new THREE.Vector3(14, 30, 40)), L1 = T.clone();
  var t0 = performance.now(), DUR = 3600, landed = false, raf, alive = true;
  var lbl = box.querySelector('.v3d-lbl'), v = new THREE.Vector3(), L = new THREE.Vector3();
  camera.position.copy(P0); camera.lookAt(L0);

  function frame(now) {
    if (!alive) return;
    var k = Math.min(1, (now - t0) / DUR), e = ease(k);
    if (!landed) {
      // arc: rise a little mid-flight, then dive in
      camera.position.lerpVectors(P0, P1, e); camera.position.y += Math.sin(e * Math.PI) * 18;
      L.lerpVectors(L0, L1, ease(Math.min(1, k * 1.3))); camera.lookAt(L);
      if (k >= 1) {
        landed = true; controls.target.copy(T); controls.enabled = true;
        controls.autoRotate = true; controls.autoRotateSpeed = 0.7;
        box.classList.add('landed');
      }
    } else controls.update();
    var tt = now / 1000;
    balloons.forEach(function (b) {
      var d = b.userData, a = d.a + tt * 0.12;
      b.position.set(T.x + Math.cos(a) * d.r, T.y + d.h + Math.sin(tt * 0.8 + d.a) * 0.6, T.z + Math.sin(a) * d.r * 0.7);
    });
    glow.material.opacity = 0.75 + Math.sin(tt * 2.2) * 0.25;
    v.copy(T).add(new THREE.Vector3(0, 2.4, 0)).project(camera);
    lbl.style.transform = 'translate(' + ((v.x + 1) / 2 * box.clientWidth) + 'px,' + ((1 - v.y) / 2 * box.clientHeight) + 'px)';
    renderer.render(scene, camera);
    raf = requestAnimationFrame(frame);
  }
  raf = requestAnimationFrame(frame);
  canvas.addEventListener('pointerdown', function () { controls.autoRotate = false; });

  function close() {
    alive = false; cancelAnimationFrame(raf);
    box.classList.remove('on'); document.body.classList.remove('v3d-open');
    window.removeEventListener('resize', size);
    setTimeout(function () {
      controls.dispose(); renderer.dispose();
      scene.traverse(function (x) { if (x.geometry) x.geometry.dispose(); if (x.material) { if (x.material.map) x.material.map.dispose(); x.material.dispose(); } });
      box.remove();
    }, 400);
  }
  box.querySelector('.v3d-x').addEventListener('click', close);
  return close;
}
