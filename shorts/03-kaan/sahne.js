import * as THREE from 'three';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import * as O from '/ortak.js';
const { S, T, D2R, scene, camera, clamp, lerp, ss, mod, mix, V, word, std, mesh, box, cyl, glow, pop, yazi, etiket, lab, c, rr, scaled, SARI } = O;
const arkaT = {}; for (const [k, a] of Object.entries({ gok: ['#9fd0ee', '#4d93c6', '#17426b'], gece: ['#12405a', '#0a2436', '#040d15'], aksam: ['#e9a56b', '#8a5a78', '#1d2445'] })) { O.arka(...a); arkaT[k] = scene.background; }
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const key = new THREE.DirectionalLight('#fff3df', 3.0); key.position.set(12, 26, 14); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 70 }); key.shadow.bias = -.0005; key.shadow.normalBias = .04;
const rim = new THREE.DirectionalLight('#9fd4ff', 1.6); rim.position.set(-14, 4, -12); const alt = new THREE.DirectionalLight('#bcd8ee', 1.0); alt.position.set(2, -14, 6); scene.add(key, rim, alt);

// ───── malzeme ─────
const iv = { value: new THREE.Matrix4() };
const boya = (renk, k = 1) => { const m = std(renk, .35, .48, { side: 2 }); m.onBeforeCompile = s => { s.uniforms.iv = iv; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vK;uniform mat4 iv;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=(iv*modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vK;float ln(float v,float w){float f=abs(fract(v)-.5);return 1.-smoothstep(w,w+fwidth(v)*1.3,.5-f);}').replace('#include <color_fragment>', `#include <color_fragment>\nfloat zz=abs(vK.z);float zg=zz*.45;float l=max(ln((vK.x+zg)/2.15,.004),ln((zz+.12)/1.55,.005));diffuseColor.rgb*=1.-.3*l*${k.toFixed(1)};diffuseColor.rgb*=.95+.1*step(.5,fract(sin(dot(floor(vec2((vK.x+zg)/2.15,(zz+.12)/1.55)),vec2(12.9,78.2)))*43758.5));`); }; return m; };
const M = { gri: boya('#7d8790'), acik: boya('#9aa3aa', .6), koyu: std('#22272b', .5, .5, { side: 2 }), nozul: std('#5a5651', .95, .32, { side: 2 }), celik: std('#c3cad0', .9, .28), cam: new THREE.MeshPhysicalMaterial({ color: '#b98a3a', metalness: .55, roughness: .06, transparent: true, opacity: .62, clearcoat: 1 }), fuze: std('#eef1f3', .2, .4), kirmizi: std('#d8202c', .1, .5), ic: std('#e8ecee', .1, .6, { side: 1 }), bakir: std('#d98a4a', .85, .3), mavi: std('#6db4e0', .85, .25), sicak: std('#ff8a3a', .3, .4, { emissive: '#ff5a10', emissiveIntensity: 1.3 }) };
const kabukM = [M.gri, M.acik, M.cam];
const ucak = new THREE.Group(); scene.add(ucak); const K = new THREE.Group(); ucak.add(K);

const PIL = new THREE.Group(); K.add(PIL);
// ───── gövde (kesit süpürme) ─────
const tablo = [ // x, üst y, omuz(chine) z, chine y, alt z, alt y, üst üs
  [10.15, .02, .015, 0, .01, -.02, 2], [9.4, .22, .24, .0, .14, -.2, 2], [8.2, .46, .5, .02, .3, -.38, 2], [6.9, .64, .74, .05, .45, -.52, 2], [5.4, .78, .92, .1, .58, -.62, 2.1], [4.0, .9, 1.06, .14, .7, -.68, 2.2], [2.4, .98, 1.55, .16, 1.0, -.72, 2.4], [.8, .98, 2.1, .14, 1.3, -.74, 2.6], [-1.6, .92, 2.25, .1, 1.45, -.72, 2.8], [-4, .82, 2.2, .08, 1.45, -.66, 3], [-6, .72, 2.05, .06, 1.35, -.6, 3.2], [-7.6, .62, 1.75, .02, 1.25, -.52, 3.4], [-8.3, .3, 1.55, 0, 1.1, -.36, 3.4]];
const kes = x => { let i = 0; while (i < tablo.length - 2 && tablo[i + 1][0] > x) i++; const P = j => tablo[clamp(j, 0, tablo.length - 1)], a = P(i), b = P(i + 1), k = clamp((a[0] - x) / (a[0] - b[0])); return a.map((_, q) => { if (!q) return x; const m0 = (P(i + 1)[q] - P(i - 1)[q]) / (P(i + 1)[0] - P(i - 1)[0] || 1) * (b[0] - a[0]), m1 = (P(i + 2)[q] - P(i)[q]) / (P(i + 2)[0] - P(i)[0] || 1) * (b[0] - a[0]); const k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * a[q] + (k3 - 2 * k2 + k) * m0 + (3 * k2 - 2 * k3) * b[q] + (k3 - k2) * m1; }); };
const BX0 = -2.4, BX1 = 2.2, BZ = .92; const xs = []; for (let i = 0; i <= 70; i++) xs.push(lerp(10.15, -8.3, i / 70)); xs.push(BX0, BX1); xs.sort((a, b) => b - a);
{ const NU = 14, sec = xs.map(x => { const [, yt, zc, yc, zl, yb, p] = kes(x), h = []; for (let i = 0; i <= NU; i++) { const a = i / NU * Math.PI / 2, z = zc * Math.sin(a) ** (2 / p); h.push([z, yc + (yt - yc) * Math.max(0, 1 - (z / zc) ** p) ** (1 / p)]); } h.push([lerp(zc, zl, .5), lerp(yc, yb, .52)], [zl, yb], [Math.min(BZ, zl * .7), yb], [0, yb]); return h; });
  const pos = []; const n = sec[0].length; for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < n - 1; j++) { if (j === n - 2 && xs[i] <= BX1 + 1e-6 && xs[i + 1] >= BX0 - 1e-6) continue; for (const s of [1, -1]) { const A = [xs[i], sec[i][j][1], s * sec[i][j][0]], B = [xs[i + 1], sec[i + 1][j][1], s * sec[i + 1][j][0]], C = [xs[i + 1], sec[i + 1][j + 1][1], s * sec[i + 1][j + 1][0]], D = [xs[i], sec[i][j + 1][1], s * sec[i][j + 1][0]]; s > 0 ? pos.push(...A, ...B, ...C, ...A, ...C, ...D) : pos.push(...A, ...C, ...B, ...A, ...D, ...C); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); mesh(toCreasedNormals(g, .5), M.gri, K); }
// kanat benzeri levha: kök/uç profilleri [x_on, x_arka, y, z, kalınlık]
const levha = (r, u, m, p, n = 6) => { const pr = q => { const [a, b, y, z, t, ny = 1, nz = 0] = q; return [[a, 0], [lerp(a, b, .3), t / 2], [lerp(a, b, .65), t / 2.4], [b, 0], [lerp(a, b, .65), -t / 2.4], [lerp(a, b, .3), -t / 2]].map(([x, h]) => [x, y + h * ny, z + h * nz]); }; const A = pr(r), B = pr(u), pos = []; for (let i = 0; i < n; i++) { const j = (i + 1) % n; pos.push(...A[i], ...B[i], ...B[j], ...A[i], ...B[j], ...A[j]); } for (let i = 1; i < n - 1; i++) pos.push(...B[0], ...B[i], ...B[i + 1]); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return mesh(g, m, p); };
const bayrakT = (() => { const G = 400, k = document.createElement('canvas'); k.width = G * 1.5; k.height = G; const g = k.getContext('2d'); g.fillStyle = '#e30a17'; g.fillRect(0, 0, G * 1.5, G); g.fillStyle = '#fff'; g.beginPath(); g.arc(.5 * G, .5 * G, .25 * G, 0, 7); g.fill(); g.fillStyle = '#e30a17'; g.beginPath(); g.arc(.5625 * G, .5 * G, .2 * G, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); for (let i = 0; i < 10; i++) { const a = Math.PI + i * Math.PI / 5, r = (i % 2 ? .125 * .382 : .125) * G; g.lineTo(.8208 * G + r * Math.cos(a), .5 * G + r * Math.sin(a)); } g.fill(); const t = new THREE.CanvasTexture(k); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
const bayrakM = new THREE.MeshStandardMaterial({ map: bayrakT, roughness: .6, side: 2 }); kabukM.push(bayrakM);
const LE = [[10.15, 0], [5.2, .95], [1.9, 2.05], [-3.2, 6.7]];
for (const s of [1, -1]) {
  levha([5.2, 1.7, .13, s * .93, .05], [1.9, 1.6, .13, s * 2.1, .05], M.gri, K);                      // kanat kökü uzantısı
  levha([1.9, -5.0, .12, s * 2.0, .34], [-3.2, -4.7, .02, s * 6.7, .07], M.gri, K);                    // kanat
  levha([-5.3, -8.2, .03, s * 1.95, .2], [-7.7, -9.15, -.02, s * 4.55, .05], M.acik, K);               // yatay kuyruk
  const e = 27 * D2R, h = 2.75, ny = -Math.sin(e), nz = Math.cos(e), k0 = [1.5 * s, .55], k1 = [s * (1.5 + h * Math.sin(e)), .55 + h * Math.cos(e)];
  levha([-3.9, -7.3, k0[1], k0[0], .22, ny, s * nz], [-6.25, -7.85, k1[1], k1[0], .06, ny, s * nz], M.gri, K);
  { const g = new THREE.PlaneGeometry(1.35, .9), u = g.attributes.uv; for (let i = 0; i < 4; i++) u.setX(i, 1 - u.getX(i)); const o = mesh(g, bayrakM, K); o.castShadow = false; const f = .52, dd = .085; o.position.set(-6.15, lerp(k0[1], k1[1], f) - dd * Math.sin(e), lerp(k0[0], k1[0], f) + s * dd * Math.cos(e)); o.rotation.x = s * e; }
  // hava alığı
  { const F = [[3.75, .5, 1.12], [3.35, .42, 2.0], [3.05, -.5, 1.62], [3.4, -.6, 1.0]], B = [[-.5, .62, 1.0], [-.5, .3, 2.12], [-.5, -.6, 1.6], [-.5, -.7, .95]], pos = []; const ic = F.map(([x, y, z]) => { const cy = -.05, cz = 1.44; return [x - .02, cy + (y - cy) * .88, cz + (z - cz) * .86]; }); const Bk = ic.map(([x, y, z]) => [x - 1.8, y * .7, 1.4 + (z - 1.4) * .7]); const q = (a, b, c2, d) => pos.push(...a, ...b, ...c2, ...a, ...c2, ...d); const sg = p => [p[0], p[1], p[2] * s]; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; q(sg(F[i]), sg(B[i]), sg(B[j]), sg(F[j])); q(sg(F[i]), sg(F[j]), sg(ic[j]), sg(ic[i])); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); mesh(g, M.gri, K); const p2 = []; const q2 = (a, b, c2, d) => p2.push(...a, ...b, ...c2, ...a, ...c2, ...d); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; q2(sg(ic[i]), sg(ic[j]), sg(Bk[j]), sg(Bk[i])); } q2(...Bk.map(sg)); const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', new THREE.Float32BufferAttribute(p2, 3)); g2.computeVertexNormals(); const dm = new THREE.MeshStandardMaterial({ color: '#0b0d0f', roughness: .9, side: 2 }); kabukM.push(dm); mesh(g2, dm, K);
    const bm = mesh(new THREE.SphereGeometry(1, 24, 16), M.gri, K, 3.15, 0, s * .98); bm.scale.set(.95, .42, .2); }
  // forsa (kırmızı-beyaz-kırmızı)
  for (const [r, m, dy] of [[.42, M.kirmizi, 0], [.28, M.fuze, .004], [.14, M.kirmizi, .008]]) { const o = mesh(new THREE.CircleGeometry(r, 40), m, K, -2.6, .2 + dy, s * 4.3); o.rotation.x = -Math.PI / 2; o.castShadow = false; }
}
{ const g = new THREE.SphereGeometry(1, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2); const o = mesh(g, M.cam, K, 5.7, .5, 0); o.scale.set(1.95, .72, .5); o.castShadow = false; const f = mesh(new THREE.TorusGeometry(.5, .028, 10, 30, Math.PI), M.koyu, K, 6.75, .52, 0); f.rotation.y = Math.PI / 2; f.scale.set(.84, 1.2, 1);
  mesh(new THREE.SphereGeometry(.17, 20, 16), M.fuze, PIL, 5.75, .9, 0); mesh(new THREE.SphereGeometry(.13, 16, 12), M.koyu, PIL, 5.83, .88, 0); box(.5, .4, .4, std('#4a5a44', 0, .8), PIL, 5.65, .6, 0); box(.12, .7, .42, M.koyu, PIL, 5.35, .76, 0); cyl(.022, 1.5, M.celik, K, 10.85, 0, 0, 'x', .008); }
// ───── motorlar ─────
const mot = new THREE.Group();  ucak.add(mot); const doner = [], alev = [], nozM = [], EZ = .8;
const alevMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: 2, uniforms: { t: { value: 0 }, g: { value: 0 } }, vertexShader: 'varying vec2 u;varying float f;void main(){u=uv;vec4 m=modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);f=abs(dot(n,normalize(-m.xyz)));gl_Position=projectionMatrix*m;}', fragmentShader: 'varying vec2 u;varying float f;uniform float t,g;void main(){float s=1.-u.y;float d=.62+.38*cos(s*34.-1.2);float n=.88+.12*sin(s*50.+t*70.)*sin(t*43.+u.x*12.);float a=pow(1.-s,1.5)*smoothstep(0.,.45,f)*n;vec3 c=mix(vec3(.55,.62,1.),vec3(1.,.42,.1),smoothstep(0.,.5,s));c=mix(c,vec3(1.,.93,.8),d*pow(1.-s,3.)*.8);gl_FragColor=vec4(c*a*g*(.65+.7*d),1.);}' });
for (const s of [1, -1]) {
  const e = new THREE.Group(); e.position.set(0, 0, s * EZ); ucak.add(e); // nozul (hep görünür)
  { const pts = [[.62, -7.5], [.64, -8.1], [.5, -9.0], [.47, -9.0], [.57, -8.1], [.55, -7.5]].map(p => new THREE.Vector2(...p)); const g = new THREE.LatheGeometry(pts, 48); g.rotateZ(-Math.PI / 2); mesh(g, M.nozul, e); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.2832, b = box(1.0, .012, .03, M.koyu, e, -8.55, .575 * Math.cos(a), .575 * Math.sin(a)); b.rotation.set(a, 0, 0); b.rotation.order = 'XYZ'; } const d = cyl(.55, .02, std('#1a0d08', .2, .8, { emissive: '#ff4a10', emissiveIntensity: 0 }), e, -7.7, 0, 0, 'x'); nozM.push(d.material); }
  for (const [r, L, op] of [[.46, 5.2, 1], [.3, 3.6, 1.2]]) { const g = new THREE.CylinderGeometry(r, .05, L, 40, 40, true); g.rotateZ(-Math.PI / 2); g.translate(-8.75 - L / 2, 0, 0); const o = new THREE.Mesh(g, alevMat()); o.userData.op = op; e.add(o); alev.push(o); }
  const gl = glow('#ff7a30', e); gl.position.set(-9.1, 0, 0); alev.push(gl);
  // iç aksam
  const m = new THREE.Group(); m.position.set(0, 0, s * EZ); mot.add(m); cyl(.07, 5.2, M.celik, m, -4.6, 0, 0, 'x');
  const kan = (x, r, n, mt, w) => { const g = new THREE.Group(); g.position.x = x; m.add(g); cyl(r * .45, .12, M.koyu, g, 0, 0, 0, 'x'); for (let i = 0; i < n; i++) { const a = new THREE.Group(); a.rotation.x = i / n * 6.2832; g.add(a); const b = box(w, r * .6, .035, mt, a, 0, r * .7, 0); b.rotation.y = .7; } doner.push(g); };
  for (let i = 0; i < 3; i++) kan(-2.2 - i * .28, .58 - i * .02, 22, M.mavi, .2); for (let i = 0; i < 7; i++) kan(-3.2 - i * .17, .47 - i * .018, 24, M.celik, .11);
  const yo = mesh(new THREE.TorusGeometry(.32, .13, 16, 40), M.sicak, m, -4.65, 0, 0); yo.rotation.y = Math.PI / 2; for (let i = 0; i < 3; i++) kan(-5.1 - i * .24, .42 + i * .04, 26, M.bakir, .14);
  const kon = new THREE.Mesh(new THREE.ConeGeometry(.2, .5, 24), M.celik); kon.rotation.z = -Math.PI / 2; kon.position.x = -1.85; m.add(kon); for (const r of [.18, .34, .48]) { const h = mesh(new THREE.TorusGeometry(r, .02, 8, 40), M.bakir, m, -6.2, 0, 0); h.rotation.y = Math.PI / 2; } for (let i = 0; i < 8; i++) { const b = box(.03, .98, .03, M.bakir, m, -6.2, 0, 0); b.rotation.x = i * Math.PI / 8; }
}
const yak = glow('#ff9a40', mot), yak2 = glow('#ff9a40', mot); yak.position.set(-4.65, 0, EZ); yak2.position.set(-4.65, 0, -EZ);
// yakıt püskürmesi
const YN = 160, yG = new THREE.InstancedMesh(new THREE.SphereGeometry(.028, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffd23a', toneMapped: false }), YN); yG.frustumCulled = false; mot.add(yG); const yP = [...Array(YN)].map((_, i) => [rnd(), rnd() * 6.28, .1 + rnd() * .4, i % 2 ? 1 : -1]);
// ───── silah yuvası ─────
const fuze = () => { const g = new THREE.Group(); cyl(.09, 2.9, M.fuze, g, 0, 0, 0, 'x'); const b = mesh(new THREE.ConeGeometry(.09, .4, 20), M.koyu, g, 1.65, 0, 0); b.rotation.z = -Math.PI / 2; cyl(.093, .08, M.kirmizi, g, .85, 0, 0, 'x'); cyl(.093, .08, std('#d9a520', .1, .5), g, .3, 0, 0, 'x'); for (let i = 0; i < 4; i++) { const h = new THREE.Group(); h.rotation.x = Math.PI / 4 + i * Math.PI / 2; g.add(h); box(.32, .2, .015, M.koyu, h, -1.25, .17, 0); box(.45, .14, .015, M.koyu, h, -.1, .15, 0); } return g; };
const yuva = new THREE.Group(); ucak.add(yuva); { const o = mesh(new THREE.BoxGeometry(BX1 - BX0, .82, BZ * 2), M.ic, yuva, (BX0 + BX1) / 2, -.33, 0); o.castShadow = false; for (let i = 0; i < 6; i++) box(.05, .1, 1.8, M.koyu, yuva, BX0 + .5 + i * .72, .0, 0); box(BX1 - BX0, .3, .05, M.koyu, yuva, -.1, -.05, 0); }
const icF = [-.66, -.24, .24, .66].map(z => { const f = fuze(); f.position.set(-.15, -.4, z); ucak.add(f); return f; });
const kapak = [1, -1].flatMap(s => { const h = new THREE.Group(); h.position.set(0, -.73, s * BZ); ucak.add(h); const d = box(BX1 - BX0, .035, BZ - .01, M.gri, h, (BX0 + BX1) / 2, 0, -s * BZ / 2); return [{ h, s }]; });
const disF = [1, -1].flatMap(s => [3.2, 4.7].map(z => { const g = new THREE.Group(); g.position.set(-1.9 - (z - 3) * .7, -.5, s * z); ucak.add(g); g.add(fuze()); box(.9, .35, .07, M.acik, g, -.1, .27, 0); return g; }));
const fIz = [...Array(30)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: yak.material.map, color: '#ffffff', transparent: true, opacity: 0, depthWrite: false })); scene.add(s); return s; }), fAlev = glow('#ffb050', scene);
// ───── bulutlar ─────
const bulT = [0, 1, 2].map(() => { const k = document.createElement('canvas'); k.width = k.height = 256; const g = k.getContext('2d'); for (let i = 0; i < 34; i++) { const a = rnd() * 6.28, d = rnd() * 62, x = 128 + d * 1.35 * Math.cos(a), y = 135 + d * .55 * Math.sin(a), r = 18 + rnd() * 38, q = g.createRadialGradient(x, y - r * .2, 0, x, y, r); q.addColorStop(0, 'rgba(255,255,255,.34)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); } const t = new THREE.CanvasTexture(k); t.colorSpace = THREE.SRGBColorSpace; return t; });
const bul = [...Array(80)].map((_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: bulT[i % 3], transparent: true, depthWrite: false, opacity: .8 })); scene.add(s); const yk = i < 14; return { s, x: rnd() * 220, y: yk ? (rnd() < .5 ? -7 - rnd() * 5 : 7 + rnd() * 9) : -16 - rnd() * 34, z: yk ? (rnd() < .5 ? -1 : 1) * (9 + rnd() * 16) : (rnd() * 2 - 1) * 75, b: yk ? 7 + rnd() * 6 : 22 + rnd() * 26, o: yk ? .5 : .85 }; });
// radar sahnesi: düz levha, çanak
const duz = new THREE.Group(); scene.add(duz); box(1.2, 2.4, 13, std('#a9b2b9', .8, .35), duz); for (let i = -3; i < 4; i++) box(.06, 2.4, .08, M.koyu, duz, .62, 0, i * 1.9);
const RX = 17.6, can = new THREE.Group(); can.position.set(RX, 0, 0); scene.add(can); { const g = new THREE.SphereGeometry(3.2, 40, 14, 0, 6.2832, 0, .75); g.rotateZ(Math.PI / 2); g.translate(3.2, 0, 0); const o = mesh(g, std('#dfe6ea', .3, .4, { side: 2 }), can); cyl(.07, 2.2, M.koyu, can, -.4, 0, 0, 'x'); mesh(new THREE.SphereGeometry(.28, 20, 14), M.kirmizi, can, -1.4, 0, 0); box(1.2, 1.2, 1.6, M.koyu, can, 1.1, -.6, 0); }

// ───── zaman ─────
const W2 = (s, i) => word(s, i).a, tP = W2('radar', 10) - .1, tKap = W2('yuva', 12), tIc = W2('yuva', 6), tAt = W2('yuva', 14) - .05, tAB = W2('motor', 5), tYk = W2('motor', 7), tHz = W2('motor', 12), tYen = W2('haber', 7);
const VK = 46;
function kamera(t) {
  if (t < S.radar.a) { const w = W2('kanca', 4); return t < w ? mix([64, 9, 41, .5, .4, 0], [48, 13, 38, .5, .2, 0], t / w) : mix([-118, 22, 40, -.5, .2, 0], [-64, 30, 38, 0, .2, 0], ss(w - .4, S.radar.a, t)); }
  if (t < S.yuva.a) return [90, 83, 122, 5.6, 0, 0];
  if (t < tIc) return mix([38, -16, 34, -.6, 0, .4], [50, -20, 30, -.9, 0, .6], (t - S.yuva.a) / (tIc - S.yuva.a));
  if (t < S.motor.a) return mix([50, -26, 25, 0, -.2, 0], [66, -56, 23, .5, -.6, 0], ss(tIc, tKap + .2, t));
  if (t < tAB) return mix([-38, 24, 23, -4.6, 0, 0], [-58, 26, 19, -5, 0, 0], (t - S.motor.a) / (tAB - S.motor.a));
  if (t < tHz) return mix([-52, 14, 20, -7.4, 0, 0], [-72, 10, 27, -8.5, 0, 0], ss(tAB, tHz, t));
  if (t < S.haber.a) return mix([-112, 10, 44, -4, 0, 0], [-128, 5, 40, -1, .3, 0], (t - tHz) / (S.haber.a - tHz));
  if (t < tYen) return mix([128, 10, 42, 0, .3, 0], [108, 7, 38, 0, .4, 0], (t - S.haber.a) / (tYen - S.haber.a));
  if (t < S.dongu.a) return mix([44, 16, 50, 0, .4, 0], [56, 12, 43, 0, .5, 0], (t - tYen) / (S.dongu.a - tYen));
  return mix([78, 4, 46, .5, .4, 0], [64, 9, 41, .5, .4, 0], ss(S.dongu.a, T, t));
}
function tavir(t) { // [yuvarlanma, yunuslama]
  if (t < S.radar.a) { const w = W2('kanca', 4); return t < w ? [lerp(26, 38, t / w), 5] : [lerp(-26, -6, ss(w, S.radar.a, t)), 3]; } if (t < S.yuva.a) return [0, 0]; if (t < S.motor.a) return [0, 0]; if (t < tHz) return [0, 0];
  if (t < S.haber.a) return [360 * ss(tHz + .5, S.haber.a - .1, t) - 12, 10]; if (t < tYen) return [lerp(24, 36, (t - S.haber.a) / (tYen - S.haber.a)), 6]; if (t < S.dongu.a) return [lerp(44, 28, (t - tYen) / 3), 8]; return [lerp(12, 26, ss(S.dongu.a, T, t)), 5]; }

// ───── radar ışınları (gerçek yansıma: gelen açı = giden açı) ─────
const isin = duzMu => { const cik = []; const N = 14, yar = duzMu ? 6.2 : 6.4; const seg = duzMu ? [[[.6, -6.5], [.6, 6.5]]] : [1, -1].flatMap(s => LE.slice(0, -1).map((p, i) => [[p[0], p[1] * s], [LE[i + 1][0], LE[i + 1][1] * s]]));
  for (let i = 0; i < N; i++) { const zt = lerp(-yar, yar, (i + .5) / N), o = [RX - 2.2, zt], d = [-1, 0]; let en = null; for (const [a, b] of seg) { const e = [b[0] - a[0], b[1] - a[1]], den = d[0] * e[1] - d[1] * e[0]; if (Math.abs(den) < 1e-9) continue; const u = ((a[0] - o[0]) * e[1] - (a[1] - o[1]) * e[0]) / den, v = ((a[0] - o[0]) * d[1] - (a[1] - o[1]) * d[0]) / den; if (u > 0 && v >= 0 && v <= 1 && (!en || u < en.u)) { const L = Math.hypot(...e); let n = [e[1] / L, -e[0] / L]; if (n[0] * d[0] + n[1] * d[1] > 0) n = n.map(q => -q); en = { u, n }; } } if (!en) continue; const h = [o[0] + d[0] * en.u, o[1] + d[1] * en.u], dn = d[0] * en.n[0] + d[1] * en.n[1]; cik.push({ o, h, L: en.u, r: [d[0] - 2 * dn * en.n[0], d[1] - 2 * dn * en.n[1]] }); } return cik; };
const isDuz = isin(true), isKaan = isin(false);
function radarCiz(t) {
  const duzMu = t < tP, R = duzMu ? isDuz : isKaan, t0 = duzMu ? S.radar.a + .15 : tP + .15, HZ = 24, PER = .42; c.lineCap = 'round'; const P = (x, z) => O.proj(V(x, 1.2, z));
  for (const q of R) for (let k = 0; k < 20; k++) { const s = (t - t0 - k * PER) * HZ; if (s < 0 || s > q.L + (duzMu ? q.L : 34)) continue; const uz = 2.0; const at = d => d < q.L ? [q.o[0] + (q.h[0] - q.o[0]) * d / q.L, q.o[1] + (q.h[1] - q.o[1]) * d / q.L] : [q.h[0] + q.r[0] * (d - q.L), q.h[1] + q.r[1] * (d - q.L)]; const cz = (a, b, r) => { if (b <= a) return; const A = P(...at(a)), B = P(...at(b)); c.beginPath(); c.moveTo(...A); c.lineTo(...B); c.strokeStyle = r; c.globalAlpha = .3; c.lineWidth = 17; c.stroke(); c.globalAlpha = 1; c.lineWidth = 7; c.stroke(); };
    cz(Math.max(0, s - uz), Math.min(s, q.L), '#5fd0ff'); if (s > q.L) cz(Math.max(q.L + .01, s - uz), s, duzMu ? '#ff4d3d' : '#4dff9a'); if (s > q.L && s < q.L + 5) { const [x, y] = P(...q.h), a = 1 - (s - q.L) / 5; c.globalAlpha = a; c.beginPath(); c.arc(x, y, 12 + 24 * (1 - a), 0, 7); c.strokeStyle = '#fff'; c.lineWidth = 5; c.stroke(); c.globalAlpha = 1; } }
  const v = duzMu ? ss(S.radar.a + 1.7, S.radar.a + 2.6, t) * (.86 + .06 * Math.sin(t * 13)) : lerp(.86, .07, ss(tP + .5, tP + 1.3, t)) + .012 * Math.sin(t * 13); rr(120, 318, 840, 92, 24, 'rgba(4,14,22,.85)'); yazi('DÖNEN YANKI', 150, 365, 40, '#fff', 800, 1, 'left'); rr(470, 346, 460, 36, 18, 'rgba(255,255,255,.14)'); if (v > .02) rr(470, 346, Math.max(26, 460 * v), 36, 18, v > .4 ? '#ff4d3d' : '#4dff9a');
}
function katman(t) {
  const w = W2('kanca', 4); O.baslik(t, 0, w, 'KAAN', '20 metrelik savaş uçağı'); O.baslik(t, w, S.radar.a, 'RADARDA', 'nasıl küçücük görünür?');
  if (t >= S.radar.a && t < S.yuva.a) { radarCiz(t); const b = t < tP; yazi(b ? 'DÜZ YÜZEY' : 'EĞİK KENAR', 540, 232, 108, b ? '#ff6a5c' : '#4dff9a', 900, pop(t, b ? S.radar.a : tP)); const [x, y] = O.proj(V(RX + 1.5, 0, 0)); yazi('RADAR', x + 215, y - 15, 50, '#fff', 800, pop(t, S.radar.a + .1)); }
  O.baslik(t, S.yuva.a, tIc, 'DIŞARIDA FÜZE', 'radarda yankı yapar', '#ff6a5c'); O.baslik(t, tIc, S.motor.a, 'GİZLİ YUVA', t < tKap ? 'füzeler gövdenin içinde' : 'kapaklar sadece atışta açılır', '#4dff9a');
  if (t >= S.yuva.a + .25 && t < tIc) disF.forEach((g, i) => { const [x, y] = O.proj(g.getWorldPosition(V(0, 0, 0))); for (let k = 0; k < 2; k++) { const f = mod(t * 1.5 + k * .5 + i * .13, 1); c.globalAlpha = (1 - f) * .9; c.beginPath(); c.arc(x, y, 30 + 95 * f, 0, 7); c.strokeStyle = '#ff4d3d'; c.lineWidth = 8; c.stroke(); } c.globalAlpha = 1; });
  O.baslik(t, S.motor.a, tAB, '2 MOTOR', 'gövdenin içine bakalım'); O.baslik(t, tAB, tHz, 'ART YAKICI', 'egzoza ikinci kez yakıt', '#ff9a4a'); O.baslik(t, tHz, S.haber.a, '1,8 MACH', 'hedeflenen en yüksek hız');
  if (t < tAB) { const L = S.motor.a; etiket('FAN', V(-2.4, .55, EZ), 850, 610, lab(t, L + .35, tAB)); etiket('KOMPRESÖR', V(-3.7, .45, EZ), 250, 560, lab(t, L + .7, tAB)); etiket('YANMA ODASI', V(-4.65, .4, EZ), 770, 1200, lab(t, L + 1.05, tAB)); }
  etiket('YAKIT', V(-6.2, .45, EZ), 850, 560, lab(t, tYk + .5, tHz - .3));
  O.baslik(t, S.haber.a, tYen, '21 ŞUBAT 2024', 'ilk uçuş'); O.baslik(t, tYen, S.dongu.a, '24 ARALIK 2026', 'yeni prototip P1 havalandı', '#ff5a5a'); O.baslik(t, S.dongu.a, T + 1, 'KAAN', '20 metrelik savaş uçağı');
  if (t < S.motor.a || t >= S.haber.a || true) O.altyazi(t); const f = t - tHz; if (f >= 0 && f < .14) { c.fillStyle = `rgba(255,255,255,${.55 * (1 - f / .14)})`; c.fillRect(0, 0, O.W, O.H); }
}
const say = (m, v, op, asil = false) => { const tr = v || asil; if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; } m.opacity = op; m.depthWrite = !v; };
const m4 = new THREE.Matrix4();
window.kare = (t, q = .95) => {
  const rad = t >= S.radar.a && t < S.yuva.a, yv = t >= S.yuva.a && t < S.motor.a, mo = t >= S.motor.a && t < tHz, hb = t >= tHz && t < S.haber.a;
  scene.background = rad ? arkaT.gece : mo ? arkaT.gece : (hb || (t >= S.haber.a && t < tYen)) ? arkaT.aksam : arkaT.gok; key.intensity = rad ? 2.2 : 3; key.color.set(hb || (t >= S.haber.a && t < tYen) ? '#ffc890' : '#fff3df');
  ucak.visible = !(rad && t < tP); duz.visible = rad && t < tP; can.visible = rad;
  const [ro, yu] = tavir(t), sal = rad || mo ? 0 : 1; ucak.rotation.set(0, 0, 0); ucak.rotation.order = 'ZXY'; ucak.rotation.z = yu * D2R + sal * .012 * Math.sin(t * 2.1); ucak.rotation.x = ro * D2R + sal * .02 * Math.sin(t * 1.7); ucak.position.y = sal * .12 * Math.sin(t * 2.6);
  // saydamlık
  const gh = mo ? lerp(.12, t < tAB ? .12 : .16, 1) : yv && t >= tIc ? lerp(.2, 1, ss(tKap - .45, tKap - .05, t)) : 1; for (const m of kabukM) say(m, gh < 1, m === M.cam ? .62 * gh : gh, m === M.cam); K.traverse(o => { if (o.isMesh && kabukM.includes(o.material) && o.material !== M.cam && o.material !== bayrakM) o.castShadow = gh > .5; });
  PIL.visible = gh > .6; mot.visible = mo; doner.forEach((d, i) => d.rotation.x = t * (i % 2 ? 17 : 17)); yak.scale.setScalar(1.8 + .2 * Math.sin(t * 31)); yak2.scale.copy(yak.scale); yak.material.opacity = yak2.material.opacity = .75;
  const ab = mo ? (t < tYk ? .12 : lerp(.12, 1, ss(tYk + .55, tYk + 1.0, t))) : hb ? 1.15 : rad ? 0 : yv ? .25 : .8, bu = t < tYk || !mo ? 0 : ss(tYk, tYk + .3, t);
  alev.forEach(o => { if (o.isSprite) { o.scale.setScalar(.01 + 3.4 * ab); o.material.opacity = .7 * Math.min(1, ab); } else { o.material.uniforms.t.value = t; o.material.uniforms.g.value = ab * o.userData.op; const L = .35 + .65 * ab; o.scale.x = L; o.position.x = -8.75 * (1 - L); } }); nozM.forEach(m => m.emissiveIntensity = .4 + 2.4 * ab);
  yG.visible = bu > 0; yP.forEach(([f, a, r, s], i) => { const k = mod(f + t * 1.7, 1), R = r * (1 - .1 * k) + .02 * Math.sin(t * 30 + i); m4.makeScale(...Array(3).fill(bu * (1 - k * .75) + 1e-4)); m4.setPosition(-6.25 - k * 1.7, R * Math.cos(a), s * EZ + R * Math.sin(a)); yG.setMatrixAt(i, m4); }); yG.instanceMatrix.needsUpdate = true;
  // silah yuvası
  disF.forEach(g => g.visible = yv && t < tIc); const ac = yv ? ss(tKap - .05, tKap + .55, t) : 0; kapak.forEach(({ h, s }) => h.rotation.x = -s * ac * 100 * D2R); yuva.visible = yv; icF.forEach(f => f.visible = yv && t >= tIc);
  const d = t - tAt; icF[2].position.set(-.15, -.4, .24); icF[2].rotation.z = 0; if (yv && d > 0) { const dus = Math.min(1.75, d * 5.2), it = Math.max(0, d - .3); icF[2].position.y = -.4 - dus; icF[2].position.x = -.15 + 62 * it * it; }
  const ucusta = yv && d > .3; fAlev.scale.setScalar(ucusta ? 1.8 : .001); fAlev.position.set(icF[2].position.x - 1.7, icF[2].position.y, .24); fIz.forEach((s, i) => { const dt = d - .3 - i * .022; s.visible = ucusta && dt > 0; if (s.visible) { const t0 = i * .022; s.position.set(-1.8 + 62 * t0 * t0 - 6 * dt, -2.15, .24); s.scale.setScalar(.5 + dt * 2.6); s.material.opacity = .7 * clamp(1 - dt / .75); } });
  // bulut
  const u = t >= S.dongu.a ? VK * (t - T) : VK * t; const gk = !rad && !mo; bul.forEach(b => { const h = b.o === .5 ? 1 : .35, x = mod(b.x - u * h, 220) - 110; b.s.visible = gk; b.s.position.set(x, b.y, b.z); b.s.scale.set(b.b * 1.5, b.b * .85, 1); b.s.material.opacity = b.o * clamp((110 - Math.abs(x)) / 25) * (camera.position.distanceTo(b.s.position) < 14 ? .25 : 1); b.s.material.color.set(hb || (t >= S.haber.a && t < tYen) ? '#ffcfb0' : '#ffffff'); });
  const Km = kamera(t).slice(); if (hb || (mo && t > tYk + .8)) { Km[3] += .06 * Math.sin(t * 71); Km[4] += .06 * Math.cos(t * 63); }
  O.sph(...Km); scene.updateMatrixWorld(); iv.value.copy(ucak.matrixWorld).invert(); return O.kompoz(q, () => katman(t));
};
const ef = []; for (const t of [S.radar.a, tP, S.yuva.a, tIc, S.motor.a, tHz, S.haber.a, tYen, S.dongu.a, W2('kanca', 4)]) ef.push({ tur: 'gecis', t, g: .2 });
ef.push({ tur: 'jet', t: 0, d: S.radar.a, g: .34 }, { tur: 'jet', t: S.yuva.a, d: S.motor.a - S.yuva.a, g: .2 }, { tur: 'jet', t: S.motor.a, d: tYk + .55 - S.motor.a, g: .2 }, { tur: 'jet', t: tYk + .5, d: S.haber.a - tYk - .5, g: .55 }, { tur: 'jet', t: S.haber.a, d: T - S.haber.a, g: .36 }, { tur: 'patlama', t: tYk + .6, d: 1.0, g: .6 }, { tur: 'patlama', t: tHz, d: .9, g: .5 }, { tur: 'gecis', t: tAt + .5, g: .6 }, { tur: 'patlama', t: tAt + .28, d: .6, g: .4 });
for (let t = S.radar.a + .15; t < S.yuva.a - .2; t += 1.1) ef.push({ tur: 'cinlama', t, g: .12 });
window.meta = { sure: T, efektler: ef };
await O.basla();
