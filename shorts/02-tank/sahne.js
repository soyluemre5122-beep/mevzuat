import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import * as O from '/ortak.js';
const { S, T, D2R, scene, camera, clamp, lerp, ss, mod, mix, V, word, std, mesh, box, cyl, poly, glow, pop, yazi, etiket, lab, c, rr, scaled, font, SARI } = O;
O.arka('#5b7f8c', '#24414e', '#0a1820');
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const key = new THREE.DirectionalLight('#ffe9c8', 3.1); key.position.set(9, 15, 10); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, far: 45 }); key.shadow.bias = -.0005; key.shadow.normalBias = .03;
const rim = new THREE.DirectionalLight('#8fd0ff', 1.8); rim.position.set(-9, 6, -8); scene.add(key, rim);

// ───── malzemeler ─────
const kamu = m => { m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vK;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=(modelMatrix*vec4(position,1.)).xyz;'); s.uniforms.iv = m.userData.iv;
  s.vertexShader = s.vertexShader.replace('varying vec3 vK;', 'varying vec3 vK;uniform mat4 iv;').replace('vK=(modelMatrix', 'vK=(iv*modelMatrix');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vK;float h3(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
    .replace('#include <color_fragment>', `#include <color_fragment>\nfloat a=n3(vK*vec3(.75,.9,.85)+3.),b=n3(vK*vec3(.8,1.,.9)+21.);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.115,.06,.028),smoothstep(.54,.56,a));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.02,.017),smoothstep(.63,.65,b));diffuseColor.rgb*=.86+.28*n3(vK*14.);`); }; return m; };
const iv = { value: new THREE.Matrix4() };
const Z = kamu(std('#46582f', .1, .7)); Z.userData.iv = iv;
const M = { koyu: std('#23282a', .5, .55), celik: std('#8d9499', .85, .38), lastik: std('#17191a', 0, .85), disli: std('#e0a63a', .85, .32), cam: std('#0c1c26', .4, .08), motor: std('#c4552d', .5, .42), krom: std('#dfe5e8', .95, .2), saft: std('#ffd23a', .6, .3), kirmizi: std('#d5402f', .35, .28), far: std('#fff6d8', 0, .2, { emissive: '#ffe9b0', emissiveIntensity: 1.4 }) };
const govdeM = [Z, M.koyu, M.cam]; // röntgen modunda saydamlaşanlar
const kok = new THREE.Group(), body = new THREE.Group(); scene.add(kok); kok.add(body);
const kabuk = new THREE.Group(); body.add(kabuk);
const ex = (pts, w, m, p, b = .02, x = 0, y = 0, z = 0) => mesh(poly(pts, w - 2 * b, b), m, p, x, y, z - w / 2 + b);
// gövde
ex([[-3.62, .62], [-3.72, 1.18], [3.05, 1.18], [3.72, .98], [3.05, .5], [-3.2, .5]], 2.32, Z, kabuk);
ex([[-3.8, 1.2], [-3.8, 1.68], [1.9, 1.68], [3.85, 1.2], [3.72, 1.13], [-3.75, 1.13]], 3.62, Z, kabuk);
for (const s of [-1, 1]) {
  for (let i = 0; i < 6; i++) box(1.14, i > 3 ? .42 : .34, .06, Z, kabuk, -3.05 + i * 1.18, i > 3 ? 1.02 : 1.06, s * 1.88);
  box(.55, .05, .66, M.koyu, kabuk, 3.72, 1.1, s * 1.5); box(.5, .3, .05, M.lastik, kabuk, -3.95, 1.0, s * 1.5).rotation.y = Math.PI / 2;
  const f = cyl(.11, .1, M.koyu, kabuk, 3.32, 1.42, s * 1.35, 'x'); cyl(.085, .02, M.far, kabuk, 3.38, 1.42, s * 1.35, 'x'); f.castShadow = false;
  cyl(.5, .05, M.koyu, kabuk, -2.95, 1.7, s * .85, 'y'); for (let i = 0; i < 9; i++) box(.96 * Math.sqrt(1 - ((i - 4) / 4.8) ** 2), .02, .03, M.celik, kabuk, -2.95, 1.735, s * .85 + (i - 4) * .1);
  box(1.1, .1, .34, M.koyu, kabuk, -1.1, 1.73, s * 1.58); cyl(.035, 3.1, M.celik, kabuk, -.2, 1.73, s * 1.3, 'x');
}
for (let i = 0; i < 7; i++) box(.05, .3, 1.9, M.koyu, kabuk, -3.8, 1.32 + 0, 0).position.y = 1.25 + i * .06;
cyl(.3, .06, Z, kabuk, 2.0, 1.7, .5, 'y'); for (let i = -1; i < 2; i++) box(.12, .09, .22, M.cam, kabuk, 2.32, 1.62, .5 + i * .26);
// kule
const kule = new THREE.Group(); kabuk.add(kule); cyl(1.22, .12, M.koyu, kule, .1, 1.74, 0, 'y');
{ const tp = [[1.35, -1.0], [1.35, 1.0], [.7, 1.38], [-1.5, 1.38], [-2.55, 1.15], [-2.55, -1.15], [-1.5, -1.38], [.7, -1.38]]; const g = poly(tp, .62, .05); g.rotateX(Math.PI / 2); mesh(g, Z, kule, 0, 2.47, 0);
  const g2 = poly(tp.map(p => [p[0] * .9 - .05, p[1] * .88]), .04, .03); g2.rotateX(Math.PI / 2); mesh(g2, Z, kule, 0, 2.58, 0);
  cyl(.36, .16, Z, kule, -.35, 2.68, .62, 'y', .33); cyl(.29, .05, M.koyu, kule, -.35, 2.78, .62, 'y'); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; const b = box(.05, .09, .15, M.cam, kule, -.35 + .33 * Math.cos(a), 2.69, .62 + .33 * Math.sin(a)); b.rotation.y = -a; }
  cyl(.33, .08, Z, kule, -.35, 2.65, -.6, 'y'); cyl(.13, .34, Z, kule, .45, 2.78, .62, 'y'); box(.2, .2, .26, Z, kule, .47, 3.0, .62); box(.02, .13, .18, M.cam, kule, .58, 3.0, .62); box(.45, .22, .36, Z, kule, 1.0, 2.68, .55); box(.02, .13, .22, M.cam, kule, 1.24, 2.69, .55);
  for (const s of [-1, 1]) { for (let i = 0; i < 4; i++) { const t = cyl(.05, .3, M.koyu, kule, .1 - i * .17, 2.25 + (i % 2) * .12, s * 1.52, 'x'); t.rotation.z = .5; t.rotation.y = -s * .5; } box(1.0, .3, .16, Z, kule, -1.05, 2.2, s * 1.47); cyl(.012, 1.8, M.koyu, kule, -2.2, 3.4, s * .9, 'y'); }
  for (let i = 0; i < 3; i++) cyl(.02, 2.2, M.koyu, kule, -2.85, 2.05 + i * .2, 0, 'z'); for (let i = 0; i < 7; i++) cyl(.018, .42, M.koyu, kule, -2.85, 2.25, -1.08 + i * .36, 'y'); }
// namlu
const namluG = new THREE.Group(); namluG.position.set(1.3, 2.1, 0); kule.add(namluG);
const boru = (m, p) => { const g = new THREE.Group(); p.add(g); cyl(.105, 4.9, m, g, 2.6, 0, 0, 'x', .125); cyl(.175, .75, m, g, 2.55, 0, 0, 'x'); for (const x of [.9, 1.8, 3.3, 4.2]) cyl(.135, .05, m, g, x, 0, 0, 'x'); cyl(.12, .16, m, g, 5.02, 0, 0, 'x'); return g; };
box(.5, .52, .95, Z, namluG, .12, 0, 0); cyl(.2, .4, Z, namluG, .5, 0, 0, 'x'); const namlu = boru(Z, namluG); cyl(.075, .01, M.lastik, namlu, 5.11, 0, 0, 'x');
const hayM = new THREE.MeshBasicMaterial({ color: '#ff5140', transparent: true, opacity: .5, depthWrite: false }); const hayG = new THREE.Group(); hayG.position.copy(namluG.position); kule.add(hayG); const hay = boru(hayM, hayG); hay.traverse(o => o.castShadow = false);
const lazer = cyl(.018, 40, new THREE.MeshBasicMaterial({ color: '#5dff8f', transparent: true, opacity: .85 }), namluG, 25.2, 0, 0, 'x'); lazer.castShadow = false;
const al1 = glow('#ff8a2a', namluG), al2 = glow('#fff0c0', namluG), alL = new THREE.PointLight('#ffb060', 0, 25, 1.4); alL.position.set(5.6, .3, .6); namluG.add(alL);
const duman = [...Array(26)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: al1.material.map, color: '#c9c4ba', transparent: true, opacity: 0, depthWrite: false })); namluG.add(s); return [s, rnd(), rnd() * 2 - 1, rnd() * 2 - 1]; });
// motor + aktarma
const ic = new THREE.Group(); body.add(ic);
{ box(1.25, .42, .62, M.motor, ic, -2.05, .92, 0); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const h = new THREE.Group(); h.position.set(-2.55 + i * .2, 1.18, s * .2); h.rotation.x = s * .75; ic.add(h); box(.17, .4, .26, M.motor, h, 0, .1, 0); box(.14, .07, .22, M.krom, h, 0, .33, 0); cyl(.04, .3, M.celik, h, 0, .1, s * .22, 'z'); }
  for (const s of [-1, 1]) { cyl(.07, 1.25, M.celik, ic, -2.05, 1.12, s * .62, 'x'); cyl(.16, .14, M.krom, ic, -1.32, 1.12, s * .5, 'x'); }
  box(.62, .56, .9, M.celik, ic, -3.02, .86, 0); for (let i = 0; i < 4; i++) box(.05, .6, .94, M.koyu.clone(), ic, -3.24 + i * .15, .86, 0); }
const saft = cyl(.075, 2.5, M.saft, ic, -3.25, .74, 0, 'z');
for (let i = 0; i < 3; i++) { const b = box(.17, .03, 2.4, M.koyu.clone(), saft, 0, 0, 0); b.rotation.z = i * Math.PI / 3; b.scale.set(1, 1, 1); }
// jiroskop
const jiro = new THREE.Group(); jiro.position.set(.25, 2.12, .35); kule.add(jiro);
const jM = std('#5fe0ff', .6, .2, { emissive: '#1a90c0', emissiveIntensity: .7 }); const tor = (r, t, m, p) => mesh(new THREE.TorusGeometry(r, t, 14, 60), m, p);
tor(.42, .022, M.krom, jiro); const j2 = new THREE.Group(); jiro.add(j2); tor(.35, .02, M.disli, j2); j2.rotation.y = Math.PI / 2; const j3 = new THREE.Group(); jiro.add(j3); cyl(.25, .07, jM, j3, 0, 0, 0, 'y'); cyl(.02, .66, M.krom, j3, 0, 0, 0, 'y'); for (let i = 0; i < 3; i++) { const b = box(.42, .075, .05, M.koyu.clone(), j3, 0, .002, 0); b.rotation.y = i * Math.PI / 3; }
const jg = glow('#4fd8ff', jiro);

// ───── palet ─────
const RS = .3438, ADIM = .18, WX = [...Array(7)].map((_, i) => 2.45 - i * 4.9 / 6);
const cemberler = [[-3.25, .74, RS], [3.2, .74, .33], [2.45, .42, .39], [-2.45, .42, .39]];
const taban = (() => { let p = []; for (const [x, y, r] of cemberler) for (let i = 0; i < 240; i++) { const a = i / 240 * 2 * Math.PI; p.push([x + r * Math.cos(a), y + r * Math.sin(a)]); }
  p.sort((a, b) => a[0] - b[0] || a[1] - b[1]); const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); const half = q => { const h = []; for (const v of q) { while (h.length > 1 && cr(h.at(-2), h.at(-1), v) <= 0) h.pop(); h.push(v); } h.pop(); return h; };
  const hull = [...half(p), ...half([...p].reverse())].reverse(); // saat yönü: altta geriye, üstte ileri
  const i0 = hull.reduce((b, v, i) => Math.hypot(v[0] - 2.45, v[1] - .03) < Math.hypot(hull[b][0] - 2.45, hull[b][1] - .03) ? i : b, 0); const q = [...hull.slice(i0), ...hull.slice(0, i0)]; q.push(q[0]);
  const L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1])); const out = []; let k = 0; const n = 420; for (let i = 0; i < n; i++) { const s = L.at(-1) * i / n; while (L[k + 1] < s) k++; const f = (s - L[k]) / (L[k + 1] - L[k]); const x = lerp(q[k][0], q[k + 1][0], f); let y = lerp(q[k][1], q[k + 1][1], f); if (y > .95 && x > -3.1 && x < 3.1) y -= .035 * Math.sin((x + 3.1) / 6.2 * Math.PI) ** 2; out.push([x, y]); } out.L = L.at(-1); return out; })();
const NB = Math.round(taban.L / ADIM), PB = taban.L / NB, sSp = taban.reduce((b, v, i) => v[0] < taban[b][0] ? i : b, 0) / taban.length * taban.L;
const renk = (g, k) => { const cc = new THREE.Color(k), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([cc.r, cc.g, cc.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const bg = (w, h, d, x, y, z, k) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); return renk(g, k); };
const baklaG = mergeGeometries([bg(.135, .05, .56, 0, 0, 0, '#9a9fa2'), bg(.1, .045, .24, 0, .04, .145, '#4a4c4d'), bg(.1, .045, .24, 0, .04, -.145, '#4a4c4d'), bg(.06, .12, .035, 0, -.07, 0, '#b8bcbf'), bg(.165, .06, .05, .04, 0, .3, '#d0d3d5'), bg(.165, .06, .05, .04, 0, -.3, '#d0d3d5')]);
const paletler = [-1, 1].map(sg => { const p = { sg, g: new THREE.Group() }; p.g.position.z = sg * 1.5; body.add(p.g); p.im = new THREE.InstancedMesh(baklaG, new THREE.MeshStandardMaterial({ vertexColors: true, metalness: .7, roughness: .45 }), NB); p.im.castShadow = p.im.receiveShadow = true; p.im.frustumCulled = false; for (let i = 0; i < NB; i++) p.im.setColorAt(i, new THREE.Color('#fff')); p.g.add(p.im);
  p.w = WX.map(x => { const w = new THREE.Group(); w.position.set(x, .42, 0); p.g.add(w); for (const z of [-.17, .17]) { cyl(.35, .17, M.lastik, w, 0, 0, z); cyl(.27, .19, Z, w, 0, 0, z); cyl(.1, .24, M.koyu, w, 0, 0, z); for (let k = 0; k < 8; k++) cyl(.022, .21, M.celik, w, .18 * Math.cos(k * Math.PI / 4), .18 * Math.sin(k * Math.PI / 4), z, 'z', .022, 8); } return w; });
  p.id = new THREE.Group(); p.id.position.set(3.2, .74, 0); p.g.add(p.id); for (const z of [-.16, .16]) { cyl(.29, .12, Z, p.id, 0, 0, z); cyl(.12, .16, M.koyu, p.id, 0, 0, z); for (let k = 0; k < 6; k++) cyl(.045, .13, M.koyu, p.id, .2 * Math.cos(k * Math.PI / 3), .2 * Math.sin(k * Math.PI / 3), z, 'z', .045, 12); }
  for (const x of [-2, -.7, .7, 2]) cyl(.09, .3, M.koyu, p.g, x, .955, 0);
  p.sp = new THREE.Group(); p.sp.position.set(-3.25, .74, 0); p.g.add(p.sp); { const s = new THREE.Shape(), n = 12; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, w = Math.PI / n; for (const [da, r] of [[-w * .95, .285], [-w * .42, .295], [-w * .2, .405], [w * .2, .405], [w * .42, .295]]) { const x = r * Math.cos(a + da), y = r * Math.sin(a + da); i || da > -w * .9 ? s.lineTo(x, y) : s.moveTo(x, y); } } s.closePath(); for (let i = 0; i < 6; i++) { const h = new THREE.Path(), a = i * Math.PI / 3; h.absarc(.18 * Math.cos(a), .18 * Math.sin(a), .045, 0, Math.PI * 2); s.holes.push(h); }
    for (const z of [-.21, .21]) mesh(new THREE.ExtrudeGeometry(s, { depth: .06, bevelEnabled: true, bevelSize: .006, bevelThickness: .01, bevelSegments: 1 }), M.disli, p.sp, 0, 0, z - .03); cyl(.13, .56, M.koyu, p.sp); cyl(.07, .6, M.disli, p.sp); }
  return p; });
const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), zz = V(0, 0, 1), bir = V(1, 1, 1);
function paletKur(p, d, dy) {
  const pts = taban.map(([x, y]) => { if (y > .5 || x < -2.95 || x > 2.95) return [x, y]; const f = clamp((2.45 - x) / (4.9 / 6), 0, 6), i = Math.min(5, Math.floor(f)); return [x, y + lerp(dy[i], dy[i + 1], ss(0, 1, f - i)) * (1 - ss(.03, .5, y))]; });
  const n = pts.length, L = [0]; for (let i = 1; i <= n; i++) L.push(L[i - 1] + Math.hypot(pts[i % n][0] - pts[i - 1][0], pts[i % n][1] - pts[i - 1][1])); const k = L[n] / taban.L;
  const at = s => { s = mod(s, L[n]); let a = 0, b = n; while (b - a > 1) { const m = a + b >> 1; L[m] <= s ? a = m : b = m; } const f = (s - L[a]) / (L[a + 1] - L[a]), q = pts[a], r = pts[(a + 1) % n]; return [lerp(q[0], r[0], f), lerp(q[1], r[1], f)]; };
  for (let i = 0; i < NB; i++) { const s = (i * PB + d) * k, a = at(s - .06), b = at(s + .06); qt.setFromAxisAngle(zz, Math.atan2(b[1] - a[1], b[0] - a[0])); m4.compose(V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), qt, bir); p.im.setMatrixAt(i, m4); }
  p.im.instanceMatrix.needsUpdate = true; p.w.forEach((w, i) => { w.position.y = .42 + dy[i]; w.rotation.z = -d / .35; }); p.id.rotation.z = -d / .33; p.sp.rotation.z = Math.PI - (.5 * PB + d - sSp) / RS;
}
const sariP = box(.165, .14, .66, new THREE.MeshBasicMaterial({ color: '#ffc800', toneMapped: false }), paletler[1].g, 0, 0, 0); sariP.castShadow = false;
// ───── araba ─────
const araba = new THREE.Group(); scene.add(araba); const arabaM = [M.kirmizi, M.cam.clone(), M.lastik.clone(), M.krom.clone()];
{ const g = new THREE.Shape(); g.moveTo(-2.05, .32); g.lineTo(-2.1, .85); g.quadraticCurveTo(-2.05, .98, -1.75, 1.0); g.lineTo(-1.1, 1.02); g.lineTo(.75, .96); g.quadraticCurveTo(1.8, .88, 2.05, .66); g.lineTo(2.08, .32); g.lineTo(1.66, .28); g.absarc(1.3, .3, .37, 0, Math.PI, false); g.lineTo(-.93, .24); g.absarc(-1.3, .3, .37, 0, Math.PI, false); g.closePath();
  mesh(new THREE.ExtrudeGeometry(g, { depth: 1.58, bevelEnabled: true, bevelSize: .06, bevelThickness: .08, bevelSegments: 4 }), arabaM[0], araba, 0, 0, -.79);
  const k = new THREE.Shape(); k.moveTo(-1.65, .98); k.quadraticCurveTo(-1.2, 1.42, -.75, 1.46); k.lineTo(.0, 1.45); k.quadraticCurveTo(.4, 1.38, 1.0, .94); k.closePath(); mesh(new THREE.ExtrudeGeometry(k, { depth: 1.3, bevelEnabled: true, bevelSize: .03, bevelThickness: .08, bevelSegments: 3 }), arabaM[1], araba, 0, 0, -.65);
  box(1.0, .05, 1.36, arabaM[0], araba, -.4, 1.475, 0); for (const x of [-.95, -.3]) for (const s of [-1, 1]) { const b = box(.07, .5, .04, arabaM[0], araba, x, 1.22, s * .72); b.rotation.x = 0; }
  for (const s of [-1, 1]) { box(.06, .13, .36, M.far, araba, 2.08, .7, s * .58); box(.05, .13, .34, std('#ff2a1a', 0, .3, { emissive: '#a01008' }), araba, -2.15, .82, s * .6); }
  araba.w = []; for (const x of [1.3, -1.3]) for (const s of [-1, 1]) { const w = new THREE.Group(); w.position.set(x, .31, s * .8); araba.add(w); cyl(.31, .2, arabaM[2], w); cyl(.2, .215, arabaM[3], w); for (let i = 0; i < 5; i++) { const b = box(.05, .36, .22, arabaM[2], w, 0, 0, 0); b.rotation.z = i * Math.PI / 5; } araba.w.push(w); } }
const AZ = 3.35, AX = .3; araba.position.set(AX, 0, AZ);
// ───── zemin ─────
const G = 46, TILE = 8; const zemG = new THREE.PlaneGeometry(G, G, 460, 1); zemG.rotateX(-Math.PI / 2);
const doku = (() => { const n = 1024, k = document.createElement('canvas'); k.width = k.height = n; const g = k.getContext('2d'); g.fillStyle = '#a58a62'; g.fillRect(0, 0, n, n); const leke = (x, y, r, f) => { for (const dx of [-n, 0, n]) for (const dy of [-n, 0, n]) { if (x + dx + r < 0 || x + dx - r > n || y + dy + r < 0 || y + dy - r > n) continue; const q = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); q.addColorStop(0, f + '.2)'); q.addColorStop(1, f + '0)'); g.fillStyle = q; g.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r); } };
  for (let i = 0; i < 130; i++) leke(rnd() * n, rnd() * n, 40 + rnd() * 130, rnd() < .5 ? 'rgba(70,50,30,' : 'rgba(225,200,150,'); for (let i = 0; i < 9000; i++) { const v = rnd(); g.fillStyle = v < .6 ? `rgba(60,42,25,${.15 + rnd() * .35})` : `rgba(235,215,175,${.15 + rnd() * .35})`; const r = 1 + rnd() * 2.6; g.fillRect(rnd() * n, rnd() * n, r, r); }
  const t = new THREE.CanvasTexture(k); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.repeat.set(G / TILE, G / TILE); return t; })();
const alfa = (() => { const k = document.createElement('canvas'); k.width = k.height = 512; const g = k.getContext('2d'), r = g.createRadialGradient(256, 256, 0, 256, 256, 256); r.addColorStop(0, '#fff'); r.addColorStop(.42, '#fff'); r.addColorStop(1, '#000'); g.fillStyle = r; g.fillRect(0, 0, 512, 512); return new THREE.CanvasTexture(k); })();
const zemin = new THREE.Mesh(zemG, new THREE.MeshStandardMaterial({ map: doku, alphaMap: alfa, transparent: true, roughness: .95, metalness: 0 })); zemin.receiveShadow = true; zemin.renderOrder = -1; scene.add(zemin);
const tasN = 150, taslar = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), std('#8a765a', 0, .9), tasN); taslar.castShadow = taslar.receiveShadow = true; taslar.frustumCulled = false; scene.add(taslar); const tas = [...Array(tasN)].map(() => ({ x: rnd() * 24, z: rnd() * 22 - 11, r: .025 + rnd() ** 4 * .14, a: rnd() * 6 }));
const izT = (() => { const k = document.createElement('canvas'); k.width = 64; k.height = 128; const g = k.getContext('2d'); g.fillStyle = 'rgba(58,40,24,.42)'; g.fillRect(0, 0, 64, 128); g.fillStyle = 'rgba(38,25,14,.6)'; g.fillRect(12, 8, 38, 50); g.fillRect(12, 70, 38, 50); const t = new THREE.CanvasTexture(k); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.repeat.x = 12 / ADIM; return t; })();
const izler = [-1, 1].map(s => { const o = new THREE.Mesh(new THREE.PlaneGeometry(12, .62), new THREE.MeshBasicMaterial({ map: izT, transparent: true, depthWrite: false })); o.rotation.x = -Math.PI / 2; o.position.set(-8.4, .006, s * 1.5); scene.add(o); return o; });
// temas alanları + yön okları
const ayak = new THREE.Group(); scene.add(ayak); const aT = new THREE.MeshBasicMaterial({ color: '#35ff8a', transparent: true, depthTest: false, toneMapped: false }), aA = new THREE.MeshBasicMaterial({ color: '#ff3b2f', transparent: true, depthTest: false, toneMapped: false });
for (const s of [-1, 1]) for (let i = 0; i < 28; i++) { const o = box(.145, .01, .62, aT, ayak, 2.5 - i * .185, .02, s * 1.5); o.castShadow = false; o.renderOrder = 9; o.userData.i = i; } for (const x of [1.3, -1.3]) for (const s of [-1, 1]) { const o = box(.13, .01, .19, aA, ayak, AX + x, .02, AZ + s * .8); o.castShadow = false; o.renderOrder = 9; o.userData.i = -1; }
const okS = new THREE.Shape([[-1, -.2], [.5, -.2], [.5, -.5], [1.2, 0], [.5, .5], [.5, .2], [-1, .2]].map(p => new THREE.Vector2(...p))); const oklar = [-1, 1].map(s => { const g = new THREE.ExtrudeGeometry(okS, { depth: .1, bevelEnabled: false }); g.rotateX(-Math.PI / 2); const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#35ff8a', toneMapped: false })); o.position.set(0, 1.9, s * 2.65); kok.add(o); return o; });

// ───── zaman çizelgesi (hız → konum) ─────
const VK = 2.4, tPiv = word('donus', 5).a, tJ = word('namlu', 4).a, tM = word('namlu', 8).a, tG = word('namlu', 13).a, tAt = word('namlu', 17).b - .02, tDur = word('yol', 4).a + .15;
const hiz = t => { if (t < S.palet.a || t >= S.dongu.a) return [VK, VK]; if (t < S.motor.a) return [0, 0]; if (t < S.yol.a) return [1.3, 1.3]; if (t < S.donus.a) return [1.3, 1.3]; if (t < S.namlu.a) { const k = ss(tPiv - .35, tPiv + .35, t); return [lerp(.7, -1.7, k), lerp(2.0, 1.7, k)]; } return [2.8, 2.8]; }; // [sol, sağ]
const HZ = 240, tab = []; { let L = 0, Rr = 0, y = 0, X = 0, Zz = 0; const N = Math.ceil(T * HZ) + 2; for (let i = 0; i < N; i++) { const t = i / HZ; for (const id of ['donus', 'namlu', 'dongu']) if (Math.abs(t - S[id].a) < .5 / HZ) y = id === 'donus' ? -.35 : 0; if (Math.abs(t - S.dongu.a) < .5 / HZ) { L = Rr = X = -VK * (T - t); Zz = 0; } tab.push([L, Rr, y, X, Zz]); const [a, b] = hiz(t), v = (a + b) / 2; L += a / HZ; Rr += b / HZ; y += (b - a) / 3 / HZ; X += v * Math.cos(y) / HZ; Zz -= v * Math.sin(y) / HZ; } }
const durum = t => { const f = clamp(t * HZ, 0, tab.length - 1.001), i = Math.floor(f); return Math.abs(tab[i + 1][3] - tab[i][3]) > 1 ? tab[i + 1] : mix(tab[i], tab[i + 1], f - i); };
const sariI = mod(Math.round(-durum(tDur)[1] / PB), NB); // tDur anında yere değen bakla
const arazi = x => .27 * (.5 * Math.sin(.95 * x) + .32 * Math.sin(1.75 * x + 1) + .18 * Math.sin(2.7 * x));
let zemA = -1;
function kamera(t, X) {
  if (t < S.palet.a) { const w = word('kanca', 4).a; return t < w + .0 ? mix([62, 6, 24, .6, 1.6, 1.1], [56, 9, 27, .3, 1.5, 1.6], t / w) : mix([50, 9, 30, .3, 1.45, 1.75], [38, 12, 33, 0, 1.4, 1.7], (t - w) / (S.palet.a - w)); }
  if (t < S.motor.a) return mix([-75, 30, 33, 0, .6, 1.4], [-89.9, 80, 31, .2, 0, 1.45], ss(S.palet.a, S.palet.a + 1.7, t));
  if (t < S.yol.a) { const w = word('motor', 6).a; return t < w ? mix([-52, 24, 19, -1.7, 1.1, 0], [-46, 20, 15.5, -2.2, 1.0, .1], (t - S.motor.a) / (w - S.motor.a)) : mix([-22, 9, 9.2, -2.95, .75, 1.5], [-8, 6, 7.4, -2.9, .72, 1.5], ss(w, S.yol.a, t)); }
  if (t < S.donus.a) return [16, 10, lerp(12.5, 10.5, ss(S.yol.a, tDur, t)), 2.35 - (X - durum(tDur)[3]), .5, 1.6];
  if (t < S.namlu.a) return mix([-90, 48, 30, 0, .6, 0], [-90, 60, 29, 0, .4, 0], (t - S.donus.a) / (S.namlu.b - S.namlu.a));
  if (t < tJ) return mix([24, 5, 27, 1.9, 1.5, 0], [30, 6, 26, 1.9, 1.5, 0], (t - S.namlu.a) / (tJ - S.namlu.a));
  if (t < tM) return mix([32, 14, 9, .5, 2.05, .3], [20, 10, 7.2, .3, 2.1, .3], ss(tJ, tM, t));
  if (t < tG) return mix([16, 3, 23, 2.6, 1.6, 0], [22, 4, 23, 2.6, 1.6, 0], (t - tM) / (tG - tM));
  if (t < S.dongu.a) return mix([68, 3, 25, .8, 1.5, 0], [74, 4, 23, .8, 1.6, 0], (t - tG) / (S.dongu.a - tG));
  return mix([78, 5, 22, .9, 1.6, .5], [62, 6, 24, .6, 1.6, 1.1], ss(S.dongu.a, T, t));
}
function katman(t, X) {
  const w = word('kanca', 4).a;
  O.baslik(t, 0, w, '60 TON', 'ama yere hafif basıyor');
  if (t >= w && t < S.palet.a) { const k = pop(t, w), b = ss(w + .2, w + 1.4, t); for (const [i, ad, v, r] of [[0, 'TANK', .9, '#35ff8a'], [1, 'ARABA', 2.2, '#ff5140']]) { const y = 215 + i * 125; scaled(540, y, k, () => { rr(-440, -54, 880, 108, 26, 'rgba(8,24,32,.88)'); yazi(ad, -410, 2, 46, '#fff', 900, 1, 'left'); rr(-200, -20, 400, 40, 20, 'rgba(255,255,255,.15)'); rr(-200, -20, Math.max(40, 400 * v / 2.4 * b), 40, 20, r); yazi((v * b).toFixed(1).replace('.', ',') + ' bar', 415, 2, 52, r, 900, 1, 'right'); }); } }
  if (t >= S.palet.a && t < S.motor.a) { const a = word('palet', 2).a, b = word('palet', 7).a; O.baslik(t, S.palet.a, a, 'BASTIĞI ALAN', 'yukarıdan bakalım'); if (t >= a) { yazi('ARABA', 850, 230, 58, '#ff6a5c', 900, pop(t, a)); yazi('4 küçük nokta', 850, 292, 40, '#fff', 800, pop(t, a)); [[1.3, -1], [1.3, 1], [-1.3, -1], [-1.3, 1]].forEach(([x, z], i) => { const [u, v] = O.proj(V(AX + x, .02, AZ + z * .8)); scaled(u, v, pop(t, a + .1 * i), () => { rr(-13, -9, 26, 18, 4, '#ff2a1a'); c.beginPath(); c.arc(0, 0, 34 + 4 * Math.sin(t * 10), 0, 7); c.lineWidth = 7; c.strokeStyle = '#fff'; c.stroke(); c.lineWidth = 4; c.strokeStyle = '#ff2a1a'; c.stroke(); }); }); } if (t >= b) { yazi('TANK', 370, 230, 74, '#35ff8a', 900, pop(t, b)); yazi('yaklaşık 6 m² çelik', 370, 300, 46, '#fff', 800, pop(t, b)); } }
  const mw = word('motor', 6).a; O.baslik(t, S.motor.a, mw, '1500 BEYGİR', 'motor arkada'); O.baslik(t, mw, S.yol.a, 'DİŞLİ ÇARK', 'paleti çeken parça');
  etiket('MOTOR', V(-2.0, 1.5, .1), 800, 560, lab(t, S.motor.a + .35, mw)); etiket('ŞANZIMAN', V(-3.0, 1.1, -.2), 240, 620, lab(t, S.motor.a + .9, mw));
  if (t >= S.yol.a && t < S.donus.a) { const d = t >= tDur && t < S.donus.a; O.baslik(t, S.yol.a, S.donus.a, d ? '0 km/s' : 'SARI PARÇA', d ? 'yerdeki parça duruyor' : 'onu takip et', d ? '#35ff8a' : SARI); const f = mod(sariI * PB + durum(t)[1], taban.L) / taban.L * taban.length, p = taban[Math.floor(f)]; const q = t < S.donus.a ? lab(t, S.yol.a + .1, S.donus.a) : 0; const [x, y] = O.proj(V(p[0], p[1], 1.85)); if (q > 0 && x > 0 && x < 1080) { c.globalAlpha = q; c.strokeStyle = SARI; c.lineWidth = 9; c.beginPath(); c.arc(x, y, 62 + 6 * Math.sin(t * 9), 0, 7); c.stroke(); c.globalAlpha = 1; } }
  if (t >= S.donus.a && t < S.namlu.a) { O.baslik(t, S.donus.a, tPiv, 'DÖNÜŞ', 'bir palet yavaş, diğeri hızlı'); O.baslik(t, tPiv, S.namlu.a, 'YERİNDE DÖNÜŞ', 'paletler ters yönde'); }
  O.baslik(t, S.namlu.a, tJ, 'NAMLU', 'neden sallanmıyor?'); O.baslik(t, tJ, tM, 'JİROSKOP', 'her sarsıntıyı ölçer'); if (t >= tM && t < tG) { O.baslik(t, tM, tG, 'DENGELEME', 'motorlar namluyu düzeltir'); const px = O.proj(hayG.localToWorld(V(4.6, 0, 0))), nx = O.proj(namluG.localToWorld(V(4.6, 0, 0))); const kk = pop(t, tM + .25), up = px[1] < nx[1]; yazi('sistem kapalı', Math.min(850, px[0]), Math.min(px[1], nx[1]) - 80, 44, up ? '#ff7a6c' : '#5dff8f', 800, up ? kk : 0); yazi('sistem kapalı', Math.min(850, px[0]), Math.max(px[1], nx[1]) + 80, 44, '#ff7a6c', 800, up ? 0 : kk); }
  O.baslik(t, tG, S.dongu.a, 'HEDEFTE', 'gövde zıplasa bile', '#5dff8f');
  O.baslik(t, S.dongu.a, T + 1, '60 TON', 'ama yere hafif basıyor');
  O.altyazi(t); const f = t - tAt; if (f >= 0 && f < .12) { c.fillStyle = `rgba(255,240,210,${.6 * (1 - f / .12)})`; c.fillRect(0, 0, O.W, O.H); }
}
window.kare = (t, q = .95) => {
  const [L, Rr, yaw, X, Zz] = durum(t), bump = t >= S.namlu.a && t < S.dongu.a, pal = t >= S.palet.a && t < S.motor.a, mot = t >= S.motor.a && t < S.yol.a, don = t >= S.donus.a && t < S.namlu.a, jir = t >= tJ && t < tM;
  // arazi + süspansiyon
  const A = bump ? 1 : 0, f = x => A * arazi(x + X); let h = 0, p = 0; if (A) { const y = WX.map(f); h = y.reduce((a, b) => a + b) / 7; let sx = 0, sy = 0; WX.forEach((x, i) => { sx += x * x; sy += x * (y[i] - h); }); p = Math.atan(sy / sx); }
  const dy = WX.map(x => clamp(f(x) - h - Math.tan(p) * x, -.24, .24));
  if (A || zemA !== 0) { const a = zemG.attributes.position; for (let i = 0; i < a.count; i++) a.setY(i, f(a.getX(i))); a.needsUpdate = true; zemG.computeVertexNormals(); zemA = A; }
  doku.offset.set(X / TILE, -Zz / TILE); kok.rotation.y = yaw; body.position.y = h + .02; body.rotation.z = p;
  tas.forEach((o, i) => { const x = mod(o.x - X, 24) - 12, z = mod(o.z + 11 - Zz, 22) - 11, r = Math.abs(x) < 4.2 && Math.abs(z) < 2 && !bump ? 0 : o.r * clamp((12 - Math.abs(x)) / 2); m4.makeRotationY(o.a).scale(V(r + 1e-5, r * .7 + 1e-5, r + 1e-5)); m4.setPosition(x, f(x), z); taslar.setMatrixAt(i, m4); }); taslar.instanceMatrix.needsUpdate = true;
  izler.forEach(o => { o.visible = !bump && !don && !pal; }); izT.offset.x = mod(X / ADIM, 1);
  paletKur(paletler[0], L, dy); paletKur(paletler[1], Rr, dy);
  sariP.visible = t >= S.yol.a && t < S.donus.a; paletler[1].im.getMatrixAt(sariI, m4); m4.decompose(sariP.position, sariP.quaternion, sariP.scale);
  // röntgen
  const gh = pal ? lerp(1, .13, ss(S.palet.a + .2, S.palet.a + 1.3, t)) : mot ? .13 : jir ? .16 : 1;
  const say = (m, v) => { if (m.transparent !== v) { m.transparent = v; m.needsUpdate = true; } };
  for (const m of govdeM) { say(m, gh < 1); m.opacity = gh; m.depthWrite = gh > .9; } kabuk.traverse(o => { if (o.isMesh && o.material === Z) o.castShadow = gh > .5; });
  for (const m of arabaM) { say(m, pal && gh < 1); m.opacity = pal ? Math.max(gh, .2) : 1; m.depthWrite = !m.transparent; }
  ic.visible = mot; saft.rotation.z = paletler[0].sp.rotation.z; jiro.visible = jir; j3.rotation.y = t * 21; jiro.rotation.z = -p; j2.rotation.x = .25 * Math.sin(t * 3); jg.scale.setScalar(1.5 + .15 * Math.sin(t * 14)); jg.material.opacity = .4;
  araba.visible = t < S.motor.a || t >= S.dongu.a; araba.w.forEach(w => w.rotation.z = -X / .31);
  ayak.visible = pal; { const a = word('palet', 2).a, b = word('palet', 7).a; aA.opacity = clamp((t - a) / .2) * (.8 + .2 * Math.sin(t * 12)); ayak.children.forEach(o => { if (o.userData.i >= 0) o.visible = t > b + o.userData.i * .035; else o.scale.setScalar(1 + 1.2 * Math.max(0, 1 - (t - a) / .3)); }); }
  oklar.forEach((o, i) => { o.visible = don; const v = hiz(t)[i]; o.scale.set(v * .95, 1, .9); o.material.color.set(v < 0 ? '#ff5140' : v < 1.2 ? '#ffb02e' : '#35ff8a'); o.material.side = 2; });
  // namlu
  namluG.rotation.z = -p; hayG.visible = bump && t >= tM && t < tG; lazer.visible = bump && t >= tM && t < S.dongu.a - .05 && t < tAt; const d = t - tAt; namlu.position.x = d > 0 && d < 1 ? -.5 * Math.min(1, d / .04) * Math.exp(-Math.max(0, d - .04) * 7) : 0;
  const fl = d >= 0 && d < .22 ? 1 - d / .22 : 0; al1.position.set(5.7, 0, 0); al2.position.set(5.4, 0, 0); al1.scale.setScalar(.01 + 7 * fl); al2.scale.setScalar(.01 + 3.6 * fl); alL.intensity = 260 * fl;
  duman.forEach(([s, a, b, e]) => { const k = clamp(d / (.7 + a * .5)); s.visible = d > 0 && k < 1; s.position.set(5.3 + (1 - Math.exp(-d * 5)) * (1 + a * 2.2), b * k * 1.1, e * k * 1.1); s.scale.setScalar(.4 + k * 1.9); s.material.opacity = .4 * (1 - k) * ss(.08, .3, d); });
  const K = kamera(t, X).slice(); if (bump) K[4] += h * .35; if (d > 0 && d < .5) { K[3] += .12 * (1 - d / .5) * Math.sin(d * 90); K[4] += .12 * (1 - d / .5) * Math.cos(d * 77); }
  O.sph(...K); scene.updateMatrixWorld(); iv.value.copy(body.matrixWorld).invert();
  return O.kompoz(q, () => katman(t, X));
};
const ef = []; const w = (t, g = .22) => ef.push({ tur: 'gecis', t, g }); for (const s of ['palet', 'motor', 'yol', 'donus', 'namlu', 'dongu']) w(S[s].a); w(word('motor', 6).a, .15); w(tJ, .18); w(tM, .18); w(tG, .22);
ef.push({ tur: 'motor', t: 0, d: S.palet.a, g: .5 }, { tur: 'motor', t: S.motor.a, d: S.namlu.a - S.motor.a, g: .42 }, { tur: 'motor', t: S.namlu.a, d: T - S.namlu.a, g: .55 }, { tur: 'cinlama', t: word('palet', 3).a, g: .16 }, { tur: 'cinlama', t: tDur, g: .22 }, { tur: 'vizilti', t: tJ, d: tM - tJ, g: .06 }, { tur: 'patlama', t: tAt, d: 1.6, g: 1.1 });
{ let o = 0; for (let t = 0; t < T; t += .004) { const n = Math.floor(durum(t)[1] / (PB * 1)); if (n !== o) { if (hiz(t)[1]) ef.push({ tur: 'palet', t, g: t >= S.motor.a && t < S.donus.a ? .05 : .03 }); o = n; } } }
window.meta = { sure: T, efektler: ef };
await O.basla();
