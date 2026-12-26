// Bölümler arası ortak: çizici, ışık, 2B katman yardımcıları
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export const W = 1080, H = 1920, D2R = Math.PI / 180;
export const zaman = await (await fetch('build/zaman.json')).json();
export const S = Object.fromEntries(zaman.sahneler.map(s => [s.id, s])), T = zaman.sure;
export const word = (sc, i) => S[sc].kelimeler.at(i);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
export const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); }, mod = (a, n) => ((a % n) + n) % n;
export const mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)), V = (x, y, z) => new THREE.Vector3(x, y, z);
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
export const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .03).texture; scene.environmentIntensity = .6;
export function arka(a, b, d) { const c = document.createElement('canvas'); c.width = 270; c.height = 480; const g = c.getContext('2d'), r = g.createRadialGradient(135, 200, 10, 135, 220, 330); r.addColorStop(0, a); r.addColorStop(.5, b); r.addColorStop(1, d); g.fillStyle = r; g.fillRect(0, 0, 270, 480); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.background = t; }
export const camera = new THREE.PerspectiveCamera(30, W / H, .1, 200); camera.setViewOffset(W, H, 0, 110, W, H);
export const sph = (az, el, d, x, y, z) => { az *= D2R; el *= D2R; camera.position.set(x + d * Math.sin(az) * Math.cos(el), y + d * Math.sin(el), z + d * Math.cos(az) * Math.cos(el)); camera.lookAt(x, y, z); camera.updateMatrixWorld(); };
export const std = (color, metalness, roughness, o = {}) => new THREE.MeshStandardMaterial({ color, metalness, roughness, ...o });
export const mesh = (g, m, p, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; o.position.set(x, y, z); p?.add(o); return o; };
export const box = (w, h, d, m, p, x, y, z) => mesh(new THREE.BoxGeometry(w, h, d), m, p, x, y, z);
export const cyl = (r, len, m, p, x = 0, y = 0, z = 0, ax = 'z', r2 = r, n = 40) => { const g = new THREE.CylinderGeometry(r2, r, len, n); if (ax === 'z') g.rotateX(Math.PI / 2); if (ax === 'x') g.rotateZ(-Math.PI / 2); return mesh(g, m, p, x, y, z); };
export const poly = (pts, depth, bevel = 0) => new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), { depth, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2 });
const gt = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
export const glow = (color, p) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: gt, color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, depthTest: false })); s.scale.setScalar(.001); p.add(s); return s; };
// ── 2B ──
export const cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); export const c = cv.getContext('2d');
export const font = (w, s) => c.font = `${w} ${s}px "Inter Display", Inter`, SARI = '#ffd23a', KOYU = 'rgba(4,12,18,.93)', UP = s => s.toLocaleUpperCase('tr');
export const rr = (x, y, w, h, r, f) => { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = f; c.fill(); };
export const pop = (t, a, d = .28) => { const k = clamp((t - a) / d); return k >= 1 ? 1 : Math.max(0, 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2); };
export const scaled = (x, y, k, f) => { if (k <= .01) return; c.save(); c.translate(x, y); c.scale(k, k); f(); c.restore(); };
export function yazi(s, x, y, px, renk = '#fff', w = 900, k = 1, al = 'center') { scaled(x, y, k, () => { font(w, px); c.textAlign = al; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineWidth = px * .22 + 4; c.strokeStyle = KOYU; c.strokeText(s, 0, 0); c.fillStyle = renk; c.fillText(s, 0, 0); }); }
export const baslik = (t, a, b, l1, l2, r = SARI) => { if (t < a || t >= b) return; const k = a === 0 ? 1 : pop(t, a); font(900, 118); const px = Math.min(118, 118 * 960 / c.measureText(l1).width); yazi(l1, 540, 262, px, r, 900, k); if (l2) yazi(l2, 540, 360, 52, '#fff', 800, k); };
const parca = zaman.sahneler.flatMap(s => { const out = []; let cur = []; const ln = () => cur.map(w => w.k).join(' ').length; s.kelimeler.forEach((w, i) => { cur.push(w); const nx = s.kelimeler[i + 1]; if (!nx || /[.:!?,]$/.test(w.k) || ln() + nx.k.length > 18) { out.push(cur); cur = []; } }); return out; });
export function altyazi(t, Y = 1405) {
  let i = parca.findIndex((p, i) => t >= p[0].a - .04 && (i === parca.length - 1 || t < parca[i + 1][0].a - .04)); if (i < 0) i = 0; const p = parca[i]; font(900, 92); c.textBaseline = 'middle'; c.textAlign = 'left'; c.lineJoin = 'round';
  const w = p.map(x => UP(x.k.replace(/[.,:]$/, ''))), sp = 24, ws = w.map(x => c.measureText(x).width), tot = ws.reduce((a, b) => a + b) + sp * (w.length - 1), sc = Math.min(1, 900 / tot) * lerp(.86, 1, pop(t, p[0].a - .04, .16));
  scaled(510, Y, sc, () => { let x = -tot / 2; w.forEach((s, j) => { const act = t >= p[j].a - .03 && (j === w.length - 1 || t < p[j + 1].a - .03); c.strokeStyle = 'rgba(4,12,18,.96)'; c.lineWidth = 24; c.strokeText(s, x, 0); c.fillStyle = act ? SARI : '#fff'; c.fillText(s, x, 0); x += ws[j] + sp; }); });
}
export const proj = v => { const q = v.clone().project(camera); return [(q.x + 1) / 2 * W, (1 - q.y) / 2 * H]; };
export function etiket(txt, v, lx, ly, k) { if (k <= .01) return; const [x, y] = proj(v); c.globalAlpha = clamp(k); font(800, 42); c.textBaseline = 'middle'; c.textAlign = 'center'; const w = c.measureText(txt).width + 44; c.strokeStyle = '#fff'; c.lineWidth = 5; c.beginPath(); c.moveTo(lx, ly); c.lineTo(lerp(lx, x, k), lerp(ly, y, k)); c.stroke(); c.beginPath(); c.arc(x, y, 11 * k, 0, 7); c.fillStyle = SARI; c.fill(); c.stroke(); scaled(lx, ly, k, () => { rr(-w / 2, -38, w, 76, 18, '#fff'); c.fillStyle = '#0a1c28'; c.fillText(txt, 0, 2); }); c.globalAlpha = 1; }
export const lab = (t, a, b) => t < a || t >= b ? 0 : clamp((t - a) / .22) * clamp((b - t) / .15);
export const kompoz = (q, f) => { renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0); const g = c.createLinearGradient(0, 0, 0, 480); g.addColorStop(0, 'rgba(4,12,18,.55)'); g.addColorStop(1, 'rgba(4,12,18,0)'); c.fillStyle = g; c.fillRect(0, 0, W, 480); f(); return cv.toDataURL('image/jpeg', q).slice(23); };
export async function basla() { await document.fonts.ready; for (const w of [800, 900]) { font(w, 50); c.fillText('İŞĞ', 0, 0); } window.kare(0); window.hazir = true; }
