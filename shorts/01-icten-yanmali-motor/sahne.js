import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ───────── ortak ─────────
const W = 1080, H = 1920, D2R = Math.PI / 180;
const zaman = await (await fetch('build/zaman.json')).json();
const S = Object.fromEntries(zaman.sahneler.map(s => [s.id, s]));
const T = zaman.sure;
const word = (sc, i) => S[sc].kelimeler.at(i);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const mod = (a, n) => ((a % n) + n) % n;
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
scene.environmentIntensity = 0.62;
{ const c = document.createElement('canvas'); c.width = 270; c.height = 480; const g = c.getContext('2d');
  const r = g.createRadialGradient(135, 200, 10, 135, 220, 330);
  r.addColorStop(0, '#2d5873'); r.addColorStop(.5, '#143145'); r.addColorStop(1, '#07131d'); g.fillStyle = r; g.fillRect(0, 0, 270, 480);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.background = t; }
const camera = new THREE.PerspectiveCamera(30, W / H, .1, 100);
camera.setViewOffset(W, H, 0, 110, W, H); // sahneyi altyazı ve arayüz için yukarı al
const key = new THREE.DirectionalLight('#fff1dc', 2.6); key.position.set(5, 12, 9); key.castShadow = true;
key.shadow.mapSize.set(1536, 1536); Object.assign(key.shadow.camera, { left: -8, right: 8, top: 9, bottom: -9, far: 40 }); key.shadow.bias = -.0006; key.shadow.normalBias = .02;
const rim = new THREE.DirectionalLight('#6cc6ff', 2.2); rim.position.set(-8, 5, -5); scene.add(key, rim);

const std = (color, metalness, roughness, o = {}) => new THREE.MeshStandardMaterial({ color, metalness, roughness, ...o });
const M = {
  celik: std('#cfd6dc', .95, .24), piston: std('#d9dde0', .8, .34), segman: std('#3b4046', .9, .35), biyel: std('#9aa6b1', .9, .33),
  krank: std('#b3a58c', .92, .3), dokum: std('#5d6f7e', .55, .5, { side: 2 }), kesit: std('#d5402f', .1, .55), su: std('#1f7fb5', .1, .3),
  gomlek: std('#aab4bc', .85, .28, { side: 2 }), kam: std('#e0b25a', .9, .28), yay: std('#e8ecef', .9, .25), seramik: std('#f7f4ec', 0, .25),
  arka: std('#26343f', .4, .7), yag: std('#d18a12', .1, .1, { transparent: true, opacity: .75 }), siyah: std('#20262b', .6, .45),
  emmeS: std('#6db9e8', .85, .25), egzozS: std('#d98a5b', .85, .25),
  cam: new THREE.MeshPhysicalMaterial({ color: '#a8dcff', metalness: 0, roughness: .05, transparent: true, opacity: .13, side: 2, depthWrite: false }),
};
const mesh = (g, m, p, sh = true) => { const o = new THREE.Mesh(g, m); o.castShadow = sh; o.receiveShadow = true; p?.add(o); return o; };
const cylZ = (r, len, m, p, x = 0, y = 0, z = 0) => { const o = mesh(new THREE.CylinderGeometry(r, r, len, 40), m, p); o.rotation.x = Math.PI / 2; o.position.set(x, y, z); return o; };
const extr = (shape, depth, bevel = 0) => new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2, curveSegments: 32 });
const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const glow = (color, p) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, depthTest: false })); p.add(s); return s; };

// ───────── geometri / kinematik ─────────
const R = .9, L = 2.9, B = 1, DECK = 4.7, CROWN = .75;
const pinY = th => R * Math.cos(th) + Math.sqrt(L * L - (R * Math.sin(th)) ** 2);
const lift = (p, a, b) => p > a && p < b ? .27 * Math.sin(Math.PI * (p - a) / (b - a)) ** 2 : 0;
const liftIn = p => lift(p, 4, 216), liftEx = p => lift(p, 504, 716);
const heat = p => p < 361 ? 0 : p < 374 ? (p - 361) / 13 : p < 540 ? lerp(1, .22, ((p - 374) / 166) ** .7) : p < 700 ? lerp(.22, 0, (p - 540) / 160) : 0;
const nrm = new THREE.Vector2(-.395, .919);              // emme supabı ekseni
const V0 = [-.5, 4.925];

function buildUnit({ cut }) {
  const g = new THREE.Group(), u = { g };
  // piston
  u.piston = new THREE.Group(); g.add(u.piston);
  const pts = [[0, .60], [.66, .60], [.80, .5], [.82, -.55], [.965, -.6], [.975, .28], [.975, .30]];
  for (const y of [.33, .45, .57]) pts.push([.975, y], [.93, y], [.93, y + .06], [.975, y + .06]);
  pts.push([.975, .72], [.95, CROWN], [.6, CROWN], [.5, CROWN - .04], [0, CROWN - .04]);
  mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), 72), Object.assign(M.piston, { side: 2 }), u.piston);
  for (const y of [.36, .48, .60]) { const r = mesh(new THREE.CylinderGeometry(.985, .985, .045, 72, 1, true), M.segman, u.piston); r.position.y = y; }
  cylZ(.21, 1.95, M.celik, u.piston);
  // biyel
  u.rod = new THREE.Group(); g.add(u.rod);
  { const s = new THREE.Shape(); s.moveTo(-.25, .3); s.lineTo(-.14, L - .2); s.lineTo(.14, L - .2); s.lineTo(.25, .3); s.closePath();
    const b = mesh(extr(s, .2, .02), M.biyel, u.rod); b.position.z = -.1;
    const s2 = new THREE.Shape(); s2.moveTo(-.12, .55); s2.lineTo(-.06, L - .45); s2.lineTo(.06, L - .45); s2.lineTo(.12, .55); s2.closePath();
    const c = mesh(extr(s2, .25), M.siyah, u.rod); c.position.z = -.125;
    for (const [r, ri, y] of [[.46, .3, 0], [.33, .2, L]]) { const q = new THREE.Shape(); q.absarc(0, 0, r, 0, Math.PI * 2); const h = new THREE.Path(); h.absarc(0, 0, ri, 0, Math.PI * 2); q.holes.push(h); const e = mesh(extr(q, .34, .02), M.biyel, u.rod); e.position.set(0, y, -.17); } }
  // krank
  u.crank = new THREE.Group(); g.add(u.crank);
  cylZ(.3, .8, M.celik, u.crank, 0, R);
  for (const z of [-.5, .26]) { const s = new THREE.Shape(); s.absarc(0, R, .42, .25, Math.PI - .25); s.lineTo(-.55, -.1); s.absarc(0, 0, 1.28, Math.PI + .35, -.35 + Math.PI * 2, false); s.lineTo(.55, -.1); s.closePath(); const w = mesh(extr(s, .22, .02), M.krank, u.crank); w.position.z = z; }
  if (cut) { cylZ(.34, 1.5, M.celik, u.crank, 0, 0, -1.2); cylZ(.3, .35, M.celik, u.crank, 0, 0, .62); cylZ(.13, .1, M.siyah, u.crank, 0, 0, .82); }
  else cylZ(.34, 1.4, M.celik, u.crank, 0, 0, -1.15), cylZ(.34, .5, M.celik, u.crank, 0, 0, .7);
  // supaplar + kamlar
  const valve = (sg, mat, lf) => {
    const a = new THREE.Group(); a.position.set(sg * V0[0], V0[1], 0); a.rotation.z = sg * Math.atan2(.395, .919); g.add(a);
    const v = new THREE.Group(); a.add(v);
    mesh(new THREE.LatheGeometry([[0, -.07], [.4, -.07], [.42, -.02], [.3, .06], [.12, .2], [.065, .4], [.065, 2.1], [0, 2.1]].map(p => new THREE.Vector2(...p)), 40), mat, v);
    const cap = mesh(new THREE.CylinderGeometry(.25, .22, .09, 32), M.siyah, v); cap.position.y = 1.98;
    const spring = mesh(new THREE.TubeGeometry(new (class extends THREE.Curve { getPoint(t) { const w = t * Math.PI * 11; return new THREE.Vector3(.18 * Math.cos(w), t, .18 * Math.sin(w)); } })(), 180, .028, 8), M.yay, a);
    const sh = new THREE.Shape(); for (let i = 0; i <= 120; i++) { const al = i / 120 * 2 * Math.PI, r = .26 + lf(al / D2R * 2) * 1; const x = r * Math.sin(al), y = -r * Math.cos(al); i ? sh.lineTo(x, y) : sh.moveTo(x, y); }
    const cam = new THREE.Group(); cam.position.y = 2.36; a.add(cam); const cm = mesh(extr(sh, .34, .01), M.kam, cam); cm.position.z = -.17;
    cylZ(.13, cut ? 1.5 : 2.3, M.celik, cam, 0, 0, cut ? -.55 : 0);
    return p => { const l = lf(p); v.position.y = -l; spring.position.y = 1.5; spring.scale.y = .46 - l; cam.rotation.z = -p / 2 * D2R; };
  };
  u.vi = valve(1, M.emmeS, liftIn); u.ve = valve(-1, M.egzozS, liftEx);
  // buji
  { const b = new THREE.Group(); g.add(b); const c = (r, h, y, m, r2 = r) => { const o = mesh(new THREE.CylinderGeometry(r2, r, h, 32), m, b); o.position.y = y; };
    c(.035, .16, 5.08, M.siyah); c(.12, .75, 5.5, M.celik); for (let i = 0; i < 8; i++) c(.135, .03, 5.2 + i * .08, M.segman); const h = mesh(new THREE.CylinderGeometry(.24, .24, .2, 6), M.celik, b); h.position.y = 6.0;
    c(.16, .7, 6.45, M.seramik, .11); c(.07, .2, 6.9, M.celik); }
  // yanma parıltısı
  u.light = new THREE.PointLight('#ff9a3c', 0, 9, 1.6); u.light.position.set(0, 4.6, .9); g.add(u.light);
  u.g1 = glow('#ff7a1a', g); u.g2 = glow('#ffe2a0', g);
  u.gas = mesh(new THREE.CylinderGeometry(.955, .955, 1, 40), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }), g, false); u.gas.receiveShadow = false;

  if (cut) {
    // blok (yarım), gömlek
    const bs = new THREE.Shape(); bs.moveTo(-1.7, 0); bs.lineTo(-1.08, 0); bs.absarc(0, 0, 1.08, Math.PI, 0, true); bs.lineTo(1.7, 0); bs.lineTo(1.7, 1.7); bs.lineTo(-1.7, 1.7); bs.closePath();
    const bg = extr(bs, DECK - 1.9); bg.rotateX(-Math.PI / 2); mesh(bg, M.dokum, g).position.y = 1.9;
    const ln = mesh(new THREE.CylinderGeometry(1.04, 1.04, DECK - 1.75, 64, 1, true, Math.PI / 2, Math.PI), M.gomlek, g); ln.position.y = (DECK + 1.75) / 2;
    const face = (pts, m, z) => { const s = pts instanceof THREE.Shape ? pts : new THREE.Shape(pts.map(p => new THREE.Vector2(...p))); const o = mesh(new THREE.ShapeGeometry(s, 32), m, g, false); o.position.z = z; return o; };
    for (const s of [-1, 1]) {
      const rc = (x0, x1, y0, y1) => (s > 0 ? [[x0, y0], [x1, y0], [x1, y1], [x0, y1]] : [[-x1, y0], [-x0, y0], [-x0, y1], [-x1, y1]]);
      face(rc(1.08, 1.7, 1.9, DECK - .03), M.kesit, .012); face(rc(1.0, 1.08, 1.75, DECK - .03), M.celik, .014); face(rc(1.26, 1.5, 2.9, 4.45), M.su, .02);
    }
    // silindir kapağı: üç parça (port altları + orta)
    const low = s => { const p = new THREE.Shape(); p.moveTo(s * 1.7, 4.7); p.lineTo(s * 1, 4.7); p.lineTo(s * .87, 4.78); p.bezierCurveTo(s * 1.0, 5.1, s * 1.2, 5.35, s * 1.7, 5.4); p.closePath(); return p; };
    const mid = new THREE.Shape(); mid.moveTo(0, 5.15); mid.lineTo(-.13, 5.09); mid.bezierCurveTo(-.38, 5.63, -1, 5.95, -1.7, 5.98); mid.lineTo(-1.7, 6.35); mid.lineTo(1.7, 6.35); mid.lineTo(1.7, 5.98); mid.bezierCurveTo(1, 5.95, .38, 5.63, .13, 5.09); mid.closePath();
    for (const sh of [low(-1), low(1), mid]) { mesh(extr(sh, 1.7), M.dokum, g).position.z = -1.7; face(sh, M.kesit, .012); }
    const bk = mesh(new THREE.BoxGeometry(3.4, 1.65, .1), M.arka, g); bk.position.set(0, 5.52, -.62);
    // karter
    const o = new THREE.Shape(); const path = (q, d) => { q.moveTo(-1.7 + d, 1.9); q.bezierCurveTo(-1.8 + d, 1.4, -2.15 + d, 1.2, -2.15 + d, .4); q.lineTo(-2.15 + d, -1.3); q.quadraticCurveTo(-2.15 + d, -2.1 + d, -1.4, -2.1 + d); q.lineTo(1.4, -2.1 + d); q.quadraticCurveTo(2.15 - d, -2.1 + d, 2.15 - d, -1.3); q.lineTo(2.15 - d, .4); q.bezierCurveTo(2.15 - d, 1.2, 1.8 - d, 1.4, 1.7 - d, 1.9); };
    path(o, 0); const inn = new THREE.Path(); path(inn, .22); const ip = inn.getPoints(32).reverse(); ip.forEach(p => o.lineTo(p.x, p.y)); o.closePath();
    mesh(extr(o, 1.7), M.dokum, g).position.z = -1.7; face(o, M.kesit, .012);
    const bkS = new THREE.Shape(); path(bkS, .1); bkS.closePath(); mesh(extr(bkS, .1), M.arka, g).position.z = -1.75;
    const oil = mesh(new THREE.BoxGeometry(3.7, .32, 1.6), M.yag, g, false); oil.position.set(0, -1.7, -.85);
  } else {
    const t = mesh(new THREE.CylinderGeometry(1.06, 1.06, 3, 48, 1, true), M.cam, g, false); t.position.y = 3.2;
    for (const y of [1.7, 4.7]) { const r = mesh(new THREE.TorusGeometry(1.06, .035, 12, 64), M.celik, g); r.rotation.x = Math.PI / 2; r.position.y = y; }
  }
  const cA = new THREE.Color('#5cc3ff'), cB = new THREE.Color('#ffb02e'), cF = new THREE.Color('#ff7a10'), cE = new THREE.Color('#8b8078'), col = new THREE.Color();
  u.set = (phi, on = 1, boost = 1) => {
    const p = mod(phi, 720), th = p * D2R, py = pinY(th), px = R * Math.sin(th), pyc = R * Math.cos(th);
    u.piston.position.y = py; u.rod.position.set(px, pyc, 0); u.rod.rotation.z = Math.atan2(px, py - pyc); u.crank.rotation.z = -th;
    u.vi(p); u.ve(p); u.crown = py + CROWN;
    const h = heat(p) * on, top = DECK + .1, hh = top - u.crown;
    u.gas.position.y = u.crown + hh / 2; u.gas.scale.y = hh;
    if (p < 180) col.copy(cA); else if (p < 360) col.lerpColors(cA, cB, (p - 180) / 180); else if (p < 540) col.copy(cF); else col.lerpColors(cF, cE, clamp((p - 540) / 60));
    u.gas.material.color.copy(col); u.gas.material.opacity = on * (p < 180 ? .16 * ss(0, 60, p) : p < 360 ? lerp(.16, .4, (p - 180) / 180) : p < 540 ? lerp(.75, .25, (p - 360) / 180) : lerp(.25, .02, (p - 540) / 180));
    const y = (u.crown + 5) / 2; u.light.intensity = 70 * h * boost; u.light.position.y = y;
    u.g1.position.set(0, y, .3); u.g2.position.set(0, lerp(4.95, y, clamp((p - 360) / 60)), .3);
    const a = 1.2 + hh; const G = cut ? 1 : 1.35; u.g1.scale.set(G * 3.6 * (.4 + h), G * a * 2.1, 1); u.g2.scale.set(G * 2.4 * h + .01, G * a * 1.15 * h + .01, 1); u.g1.material.opacity = .85 * h * boost; u.g2.material.opacity = h * boost;
  };
  return u;
}

// ───────── tek silindir + gaz parçacıkları ─────────
const tek = buildUnit({ cut: true }); scene.add(tek.g);
const N = 620, P = [];
for (let i = 0; i < N; i++) { const rr = Math.sqrt(rnd()) * .9, a = rnd() * 6.283, w = rnd(); P.push({ x: rr * Math.cos(a), z: rr * Math.sin(a), w, f: i % 5 === 0, e: 12 + 188 * rnd(), q: 512 + 170 * clamp((1 - w) * .75 + rnd() * .25), j: rnd() * 6.28, s: .75 + rnd() * .6, o: (rnd() - .5) * .42, oz: (rnd() - .5) * .6 }); }
const pg = new THREE.BufferGeometry(); const aP = new Float32Array(N * 3), aC = new Float32Array(N * 3), aS = new Float32Array(N);
pg.setAttribute('position', new THREE.BufferAttribute(aP, 3)); pg.setAttribute('c', new THREE.BufferAttribute(aC, 3)); pg.setAttribute('s', new THREE.BufferAttribute(aS, 1));
const pm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: H / 2 / Math.tan(15 * D2R) } },
  vertexShader: 'attribute vec3 c;attribute float s;varying vec3 v;uniform float k;void main(){v=c;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=s*k/-m.z;if(s<=0.)gl_Position=vec4(2.,2.,2.,1.);}',
  fragmentShader: 'varying vec3 v;void main(){vec2 p=gl_PointCoord*2.-1.;float r=dot(p,p);if(r>1.)discard;float l=.62+.5*max(0.,dot(normalize(vec3(p.x,-p.y,sqrt(1.-r))),normalize(vec3(-.4,.7,.6))));gl_FragColor=vec4(v*l,.92*(1.-smoothstep(.75,1.,r)));\n#include <colorspace_fragment>\n}' });
const puan = new THREE.Points(pg, pm); puan.frustumCulled = false; puan.renderOrder = 5; tek.g.add(puan);
const bez = (a, b, c, d, t) => { const u = 1 - t; return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d; };
const roof = x => 4.72 + .4 * (1 - Math.abs(x));
const C = k => new THREE.Color(k), c1 = C('#58c6ff'), c2 = C('#ffa51f'), c3 = C('#fff0b0'), c4 = C('#ff6a12'), c5 = C('#8d8781'), tmp = new THREE.Color();
function gaz(phi, t, on) {
  const p = mod(phi, 720), cr = tek.crown; puan.visible = on > 0;
  P.forEach((q, i) => {
    let s = .085 * q.s; const jx = .035 * Math.sin(t * 7 + q.j), jy = .035 * Math.cos(t * 6 + q.j * 2);
    let x = q.x + jx, y = cr + .05 + q.w * (roof(q.x) - cr - .1) + jy * .5, z = q.z;
    const TR = 34, E = p - q.e;                       // emme yolu
    if (p < 360 && E < 0) { const k = 1 + E / TR; if (k < 0) s = 0; else { x = bez(-2.9, -1.6, -1.0, -.78, k) ; y = bez(5.72, 5.72, 5.62, 5.0, k) + q.o * (1 - k * .5); z = q.oz * .8; } }
    else if (p < 360 && E < 40) { const k = ss(0, 40, E), sx = q.o > 0 ? -.98 : -.12; x = lerp(sx, x, k); y = lerp(4.86, y, k); }
    const O = p - q.q;                                // egzoz yolu
    if (O > 0) { const k = O / TR; if (k < .4) { const m = k / .4; x = lerp(x, .72, m); y = lerp(y, 4.95, m); z = lerp(z, q.oz * .7, m); } else { const m = (k - .4) / .9; if (m > 1) s = 0; else { x = bez(.76, 1.0, 1.6, 3.0, m); y = bez(5.0, 5.62, 5.72, 5.74, m) + q.o * (.5 + m * .5); z = q.oz * .8; s *= 1 + m * .7; } } }
    if (p < 180) tmp.copy(q.f ? c2 : c1);
    else if (p < 360) tmp.copy(q.f ? c2 : c1).lerp(c2, .55 * ((p - 180) / 180) ** 2);
    else { const d = Math.hypot(x, y - 5.05, z), front = (p - 360) / 16 * 1.4; if (d > front && p < 385) tmp.copy(q.f ? c2 : c1).lerp(c2, .55); else { tmp.copy(c3).lerp(c4, ss(370, 470, p + 30 * Math.sin(q.j))).lerp(c5, ss(490, 590, p)); s *= 1.15; } }
    aP.set([x, y, z], i * 3); aC.set([tmp.r, tmp.g, tmp.b], i * 3); aS[i] = s * on;
  });
  for (const k in pg.attributes) pg.attributes[k].needsUpdate = true;
}
const kiv = glow('#bfe4ff', tek.g); kiv.position.set(0, 4.99, .3);
const kivL = new THREE.PointLight('#cfeaff', 0, 6); kivL.position.set(0, 4.9, .8); tek.g.add(kivL);

// ───────── dört silindir ─────────
const dort = new THREE.Group(); scene.add(dort);
const OFF = [0, 540, 180, 360], AR = 2.35;              // ateşleme sırası 1-3-4-2
const U4 = OFF.map((o, i) => { const u = buildUnit({ cut: false }); u.g.position.z = (1.5 - i) * AR; dort.add(u.g); return u; });
const fly = new THREE.Group(); fly.position.z = -1.5 * AR - 1.75; dort.add(fly);
{ const s = new THREE.Shape(); s.absarc(0, 0, 1.75, 0, Math.PI * 2); for (let i = 0; i < 6; i++) { const h = new THREE.Path(), a = i * Math.PI / 3; h.absarc(1.05 * Math.cos(a), 1.05 * Math.sin(a), .3, 0, Math.PI * 2); s.holes.push(h); } mesh(extr(s, .3, .03), M.biyel, fly);
  for (let i = 0; i < 60; i++) { const t = mesh(new THREE.BoxGeometry(.09, .12, .28), M.siyah, fly); const a = i / 60 * 6.2832; t.position.set(1.81 * Math.cos(a), 1.81 * Math.sin(a), .15); t.rotation.z = a; } }
const kas = new THREE.Group(); kas.position.z = 1.5 * AR + 1.05; dort.add(kas);
{ const o = mesh(new THREE.LatheGeometry([[0, -.2], [.8, -.2], [.8, -.12], [.66, -.05], [.66, .05], [.8, .12], [.8, .2], [.3, .2], [.3, .1], [0, .1]].map(p => new THREE.Vector2(...p)), 60), M.siyah, kas); o.rotation.x = Math.PI / 2; const k = mesh(new THREE.BoxGeometry(.12, .5, .05), M.kam, kas); k.position.set(0, .45, .21); }

// ───────── zaman çizelgesi ─────────
const FAZ = 380;                                       // ilk karede 1. silindir patlasın
const HIZ4 = 720 * Math.round(T * 1.05) / T;           // döngü sonunda faz kapanır
const tCak = word('atesleme', 3).a, tGaz = word('atesleme', 6).b;
function phiTek(t) {
  const k = (s, a, b, f = ss) => lerp(a, b, f(S[s].a, S[s].b, t));
  if (t < S.emme.a) return lerp(-400, 0, clamp((t - S.tanitim.a) / (S.emme.a - S.tanitim.a)));
  if (t < S.emme.b) return k('emme', 0, 180);
  if (t < S.sikistirma.b) return k('sikistirma', 180, 352);
  if (t < tCak) return lerp(352, 360, clamp((t - S.atesleme.a) / (tCak - S.atesleme.a)));
  if (t < tGaz) return lerp(360, 384, ((t - tCak) / (tGaz - tCak)));
  if (t < S.egzoz.a) return lerp(384, 540, 1 - (1 - clamp((t - tGaz) / (S.egzoz.a - tGaz))) ** 1.8);
  if (t < S.krank.a) return k('egzoz', 540, 720);
  const d = t - S.krank.a; return 720 + 430 * (d - .6 * (1 - Math.exp(-d / .6)));
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const sph = (az, el, d, tx, ty, tz) => { camera.position.set(tx + d * Math.sin(az * D2R) * Math.cos(el * D2R), ty + d * Math.sin(el * D2R), tz + d * Math.cos(az * D2R) * Math.cos(el * D2R)); camera.lookAt(tx, ty, tz); };
const mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
//               az  el  uzaklık  hedef
const A0 = [40, 15, 23.5, 0, 3.7, -.2];
function kamera(t) {
  const q = word('kanca', 6).a;
  if (t < q) return mix(A0, [56, 11, 20.5, 0, 3.8, 0], t / q);
  if (t < S.tanitim.a) { const k = (t - q) / (S.tanitim.a - q); return mix([-40, 4, 21, 0, 2.9, .3], [-26, 8, 18.5, 0, 2.9, 1], k); }
  if (t < S.emme.a) return mix([-30, 10, 22, 0, 3.3, 0], [-8, 5, 19, 0, 3.6, 0], ss(S.tanitim.a, S.emme.a, t));
  if (t < S.sikistirma.a) return mix([-8, 5, 18.5, 0, 4.7, 0], [-16, 6, 16.6, 0, 4.9, 0], ss(S.emme.a, S.emme.b, t));
  if (t < S.atesleme.a) return mix([-16, 6, 16.6, 0, 4.9, 0], [-4, 3, 12.5, 0, 5.0, 0], ss(S.sikistirma.a, S.sikistirma.b, t));
  if (t < tGaz) return mix([6, 2, 10.5, 0, 5.1, 0], [2, 2, 9.2, 0, 5.0, 0], (t - S.atesleme.a) / (tGaz - S.atesleme.a));
  if (t < S.egzoz.a) return mix([2, 2, 9.2, 0, 5.0, 0], [10, 4, 17.5, 0, 4.5, 0], 1 - (1 - (t - tGaz) / (S.egzoz.a - tGaz)) ** 3);
  if (t < S.krank.a) return mix([10, 5, 17.5, .1, 4.7, 0], [18, 7, 15.8, .3, 5.0, 0], ss(S.egzoz.a, S.egzoz.b, t));
  if (t < S.sorun.a) return mix([26, 8, 14.5, 0, 1.4, 0], [-22, 4, 13.2, 0, .9, 0], ss(S.krank.a, S.krank.b, t));
  if (t < S.dortlu.a) return mix([-12, 5, 22.5, 0, 3.7, 0], [-4, 4, 21, 0, 3.7, 0], (t - S.sorun.a) / (S.sorun.b - S.sorun.a));
  return mix([-8, 24, 25, 0, 3.9, 0], A0, ss(S.dortlu.a, T, t) );
}
// ───────── 2B katman ─────────
const cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); const c = cv.getContext('2d');
const font = (w, s) => c.font = `${w} ${s}px "Inter Display", Inter`;
const SARI = '#ffd23a', UP = s => s.toLocaleUpperCase('tr');
const rr = (x, y, w, h, r, f) => { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = f; c.fill(); };
const pop = (t, a, d = .28) => { const k = clamp((t - a) / d); return k >= 1 ? 1 : 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2; };
const scaled = (x, y, k, f) => { if (k <= 0.01) return; c.save(); c.translate(x, y); c.scale(k, k); f(); c.restore(); };
const parca = zaman.sahneler.flatMap(s => { const out = []; let cur = []; const ln = () => cur.map(w => w.k).join(' ').length;
  s.kelimeler.forEach((w, i) => { cur.push(w); const nx = s.kelimeler[i + 1]; if (!nx || /[.:!?,]$/.test(w.k) && !(ln() < 5) || ln() + nx.k.length > 19) { out.push(cur); cur = []; } }); return out; });
function altyazi(t) {
  let i = parca.findIndex((p, i) => t >= p[0].a - .04 && (i === parca.length - 1 || t < parca[i + 1][0].a - .04)); if (i < 0) i = 0;
  const p = parca[i]; font(900, 92); c.textBaseline = 'middle'; c.textAlign = 'left'; c.lineJoin = 'round';
  const w = p.map(x => UP(x.k.replace(/[.,:]$/, ''))), sp = 24, ws = w.map(x => c.measureText(x).width), tot = ws.reduce((a, b) => a + b) + sp * (w.length - 1);
  const sc = Math.min(1, 900 / tot) * lerp(.86, 1, pop(t, p[0].a - .04, .16));
  scaled(510, 1405, sc, () => { let x = -tot / 2; w.forEach((s, j) => { const act = t >= p[j].a - .03 && (j === w.length - 1 || t < p[j + 1].a - .03);
    c.strokeStyle = 'rgba(4,12,18,.96)'; c.lineWidth = 24; c.strokeText(s, x, 0); c.fillStyle = act ? SARI : '#fff'; c.fillText(s, x, 0); x += ws[j] + sp; }); });
}
const proj = v => { const q = v.clone().project(camera); return [(q.x + 1) / 2 * W, (1 - q.y) / 2 * H]; };
function etiket(txt, v, lx, ly, k) { // 3B noktaya bağlı etiket
  if (k <= .01) return; const [x, y] = proj(v); c.globalAlpha = clamp(k); font(800, 40); c.textBaseline = 'middle'; c.textAlign = 'center'; const w = c.measureText(txt).width + 44;
  c.strokeStyle = '#fff'; c.lineWidth = 5; c.beginPath(); c.moveTo(lx, ly); c.lineTo(lerp(lx, x, k), lerp(ly, y, k)); c.stroke(); c.beginPath(); c.arc(x, y, 11 * k, 0, 7); c.fillStyle = SARI; c.fill(); c.stroke();
  scaled(lx, ly, k, () => { rr(-w / 2, -36, w, 72, 18, '#fff'); c.fillStyle = '#0a1c28'; c.fillText(txt, 0, 2); }); c.globalAlpha = 1;
}
const AD = ['EMME', 'SIKIŞTIRMA', 'ATEŞLEME', 'EGZOZ'], RK = ['#4db8f5', '#ffa51f', '#ff5a2a', '#a79f98'], IDS = ['emme', 'sikistirma', 'atesleme', 'egzoz'];
function baslik(t, a, b, l1, l2) { const k = a === 0 ? 1 : pop(t, a); if (t < a || t >= b) return; scaled(540, 262, k, () => { c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  font(900, 124); c.strokeStyle = 'rgba(4,12,18,.9)'; c.lineWidth = 26; c.strokeText(l1, 0, 0); c.fillStyle = SARI; c.fillText(l1, 0, 0); font(800, 54); c.lineWidth = 18; c.strokeText(l2, 0, 98); c.fillStyle = '#fff'; c.fillText(l2, 0, 98); }); }
function katman(t) {
  const g = c.createLinearGradient(0, 0, 0, 480); g.addColorStop(0, 'rgba(4,12,18,.6)'); g.addColorStop(1, 'rgba(4,12,18,0)'); c.fillStyle = g; c.fillRect(0, 0, W, 480);
  const q = word('kanca', 6).a;
  baslik(t, 0, q, 'SANİYEDE 100', 'patlama · 4 silindir, 3000 dev/dk');
  baslik(t, q, S.tanitim.a, 'MOTOR', 'nasıl çalışır?');
  const si = IDS.findIndex(s => t >= S[s].a && t < S[s].b);
  if (si >= 0) {
    const a = S[IDS[si]].a, k = pop(t, a);
    scaled(540, 270, k, () => { font(900, 100); const w = c.measureText(AD[si]).width, tw = w + 160; c.textBaseline = 'middle'; c.textAlign = 'center';
      c.beginPath(); c.arc(-tw / 2 + 62, 0, 66, 0, 7); c.fillStyle = RK[si]; c.fill(); c.fillStyle = '#07131d'; font(900, 92); c.fillText(si + 1, -tw / 2 + 62, 4);
      font(900, 100); c.lineJoin = 'round'; c.strokeStyle = 'rgba(4,12,18,.9)'; c.lineWidth = 22; c.strokeText(AD[si], 80, 2); c.fillStyle = '#fff'; c.fillText(AD[si], 80, 2); });
    for (let i = 0; i < 4; i++) { const x = 240 + i * 153; rr(x, 372, 140, 14, 7, 'rgba(255,255,255,.22)'); const f = i < si ? 1 : i > si ? 0 : (t - a) / (S[IDS[si]].b - a); if (f > .02) rr(x, 372, Math.max(14, 140 * f), 14, 7, RK[i]); }
  }
  const lab = (sc, a, b) => t < S[sc].a || t >= S[sc].b ? 0 : clamp((t - a) / .22) * clamp((b - t) / .15);
  etiket('PİSTON', V(.55, tek.crown - .35, .8), 860, 760, lab('tanitim', S.tanitim.a + .1, S.tanitim.b));
  etiket('HAVA + YAKIT', V(-1.6, 5.7, 0), 235, 500, lab('emme', word('emme', 4).a - .1, S.emme.b));
  etiket('SUPAP', V(-.95, 6.0, .1), 700, 480, lab('emme', word('emme', 2).a, S.emme.b));
  etiket('BUJİ', V(0, 6.1, .25), 830, 520, lab('atesleme', word('atesleme', 2).a, tGaz));
  { const k = lab('atesleme', word('atesleme', 4).a, S.atesleme.b); if (k > 0) scaled(540, 1180, pop(t, word('atesleme', 4).a), () => { font(900, 120); c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = 26; c.strokeStyle = 'rgba(4,12,18,.92)'; c.strokeText('2000 °C', 0, 0); c.fillStyle = '#ff8a2a'; c.fillText('2000 °C', 0, 0); }); }
  etiket('YANMIŞ GAZ', V(1.6, 5.7, 0), 800, 500, lab('egzoz', word('egzoz', 3).a, S.egzoz.b));
  etiket('KRANK MİLİ', V(0, 0, .85), 800, 1160, lab('krank', S.krank.a + .1, S.krank.b));
  etiket('BİYEL KOLU', V(tek.rod.position.x * .55, tek.rod.position.y * .45 + pinY(mod(phiTek(t), 720) * D2R) * .55, .15), 220, 520, t < S.krank.a + 2.1 ? lab('krank', S.krank.a + .5, S.krank.a + 2.1) : 0);
  if (t >= S.sorun.a && t < S.sorun.b) { const tb = word('sorun', 4).a; for (let i = 0; i < 4; i++) { const x = 162 + i * 252, k = pop(t, S.sorun.a + i * .09), on = t >= tb && i === 2; scaled(x, 290, k * (on ? 1.12 : 1), () => { c.globalAlpha = t >= tb && !on ? .5 : 1; rr(-118, -88, 236, 176, 28, on ? RK[2] : '#1b3444'); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; font(900, 78); c.fillText(i + 1, 0, -24); font(800, 31); c.fillText(t >= tb ? (on ? 'GÜÇ' : 'güç yok') : AD[i], 0, 48); c.globalAlpha = 1; }); } }
  if (t >= S.dortlu.a) { const cik = clamp((T - .25 - t) / .2);
    for (let i = 0; i < 4; i++) { const p = mod(HIZ4 * t + FAZ - OFF[i], 720), on = p >= 360 && p < 540, x = 186 + i * 236; scaled(x, 270, pop(t, S.dortlu.a + .08 * i) * cik * (on ? 1.18 : 1), () => { c.beginPath(); c.arc(0, 0, 78, 0, 7); c.fillStyle = on ? '#ff5a2a' : '#1b3444'; c.fill(); c.lineWidth = 7; c.strokeStyle = on ? SARI : 'rgba(255,255,255,.55)'; c.stroke(); font(900, 88); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.fillText(i + 1, 0, 5); }); }
    scaled(540, 402, pop(t, S.dortlu.a + .3) * cik, () => { font(800, 48); c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = 18; c.strokeStyle = 'rgba(4,12,18,.9)'; const m = 'Ateşleme sırası 1-3-4-2'; c.strokeText(m, 0, 0); c.fillStyle = '#fff'; c.fillText(m, 0, 0); }); }
  altyazi(t);
  // sahne geçişi: kısa beyaz parlama
  for (const s of ['tanitim', 'atesleme', 'dortlu']) { const d = t - S[s].a; if (d >= 0 && d < .13) { c.fillStyle = `rgba(255,255,255,${.4 * (1 - d / .13)})`; c.fillRect(0, 0, W, H); } }
}
const atesler = []; // ses efektleri için ateşleme anları
{ let o = phiTek(S.krank.a); for (let t = S.krank.a; t < S.dortlu.a; t += .002) { const n = phiTek(t); if (mod(o, 720) < 360 && mod(n, 720) >= 360) atesler.push([t, 1]); o = n; }
  for (let k = 0; ; k++) { const t = (k * 180 + 360 - FAZ + 180) / HIZ4; if (t >= T) break; if (t >= 0 && (t < S.tanitim.a || t >= S.dortlu.a)) atesler.push([t, 0]); } }
window.meta = { sure: T, tCak, tGaz, atesler };
window.kare = (t, q = .95) => {
  const dortMu = t < S.tanitim.a || t >= S.dortlu.a; dort.visible = dortMu; tek.g.visible = !dortMu;
  if (dortMu) { const f = HIZ4 * t + FAZ; U4.forEach((u, i) => u.set(f - OFF[i], 1, 1.25)); fly.rotation.z = kas.rotation.z = -f * D2R; }
  else { const f = phiTek(t), on = t < S.emme.a ? 0 : 1; tek.set(f, on, .55); gaz(f, t, on);
    const d = t - tCak, k = d > -.12 && d < .3 ? (d < 0 ? .5 + .5 * Math.sin(d * 190) : 1 - d / .3) : 0; kiv.material.opacity = k; kiv.scale.setScalar(.01 + 1.7 * k); kivL.intensity = 40 * k; }
  let K = kamera(t).slice(); const sd = t - tGaz; if (sd > -.0 && sd < .45) { const a = .09 * (1 - sd / .45); K[3] += a * Math.sin(sd * 95); K[4] += a * Math.cos(sd * 83); }
  sph(...K); camera.updateMatrixWorld(); renderer.render(scene, camera);
  c.drawImage(renderer.domElement, 0, 0); katman(t);
  return cv.toDataURL('image/jpeg', q).slice(23);
};
await document.fonts.ready; for (const w of [800, 900]) { font(w, 50); c.fillText('İŞĞ', 0, 0); }
window.kare(0); window.hazir = true;
