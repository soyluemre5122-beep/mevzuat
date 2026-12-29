// Sinematik çizim altyapısı: gerçek anatomi modeli, alan ışığı, alan derinliği, film son işlemi.
// Her kare N alt örnekten biriktirilir: kenar yumuşatma + lens bulanıklığı + yumuşak gölge birlikte çözülür.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
export const W = 1080, H = 1920, RW = window.TASLAK ? 540 : 810, RH = RW * 16 / 9; // RW: 3B çizim çözünürlüğü (yazı hep 1080)
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, mod = (a, n) => ((a % n) + n) % n;
export const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * k * (k * (6 * k - 15) + 10); };
export const mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)), V = (x, y, z) => new THREE.Vector3(x, y, z);
export const zaman = await (await fetch('build/zaman.json')).json(), S = Object.fromEntries(zaman.sahneler.map(s => [s.id, s])), T = zaman.sure, word = (s, i) => S[s].kelimeler.at(i);
export const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); renderer.setSize(RW, RH);
renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.localClippingEnabled = true;
export const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(24, W / H, .02, 60);
export const std = (color, roughness = .6, o = {}) => new THREE[o.clearcoat || o.sheen ? 'MeshPhysicalMaterial' : 'MeshStandardMaterial']({ color, roughness, metalness: 0, ...o });
export const mesh = (g, m, p, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; o.position.set(x, y, z); p?.add(o); return o; };

// stüdyo ortamı: karanlık oda + softbox'lar [x, y, z, en, boy, renk, güç]
export function studyo(kutular, taban = '#0a0a0a') {
  const s = new THREE.Scene(); s.background = new THREE.Color(taban);
  for (const [x, y, z, w, h, r, g] of kutular) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(r).multiplyScalar(g), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }
  return new THREE.PMREMGenerator(renderer).fromScene(s, .02).texture;
}

// ── model: insan.glb parçaları dünya koordinatında (metre) ──
const gl = window.MODEL === 'yok' ? { scene: new THREE.Group() } : await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(window.MODEL || '/model/insan.glb'); gl.scene.updateMatrixWorld(true);
const ham = {};
gl.scene.traverse(o => {
  if (!o.isMesh) return;
  const g = new THREE.BufferGeometry(), v = V(0, 0, 0), nm = new THREE.Matrix3().getNormalMatrix(o.matrixWorld);
  for (const k of ['position', 'normal']) { const a = o.geometry.attributes[k]; if (!a) continue; const b = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); if (k === 'position') v.applyMatrix4(o.matrixWorld); else v.applyMatrix3(nm).normalize(); v.toArray(b, i * 3); } g.setAttribute(k, new THREE.BufferAttribute(b, 3)); }
  g.setIndex(o.geometry.index); if (!g.attributes.normal) g.computeVertexNormals(); let ad = o; while (ad && !/^[a-z]+(_[a-z]+)*$/.test(ad.name)) ad = ad.parent; ham[ad ? ad.name : o.name] = g;
});
export const parcaAdlari = Object.keys(ham);
// y0-y1 dışındaki üçgenleri atar (büst için)
export function parca(ad, y0 = -1, y1 = 9) {
  const g = ham[ad]; if (y0 < 0 && y1 > 8) return g;
  const p = g.attributes.position, ix = g.index.array, o = [];
  for (let i = 0; i < ix.length; i += 3) { const a = p.getY(ix[i]), b = p.getY(ix[i + 1]), d = p.getY(ix[i + 2]); if (Math.min(a, b, d) > y0 && Math.max(a, b, d) < y1) o.push(ix[i], ix[i + 1], ix[i + 2]); }
  const n = new THREE.BufferGeometry(); n.setAttribute('position', p); n.setAttribute('normal', g.attributes.normal); n.setIndex(o); return n;
}

// kendi heykellerimiz (heykel.py çıktısı)
export async function heykel(ad) { const b = await (await fetch(`/model/${ad}.bin`)).arrayBuffer(), [n, m] = new Uint32Array(b, 0, 2), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(b, 8, n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(b, 8 + n * 12, n * 3), 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, 8 + n * 24, m), 1)); return g; }

// ── biriktirme ve film ──
const kareRT = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType }), top = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const yar = [0, 1].map(() => new THREE.WebGLRenderTarget(RW / 4 | 0, RH / 4 | 0, { type: THREE.HalfFloatType, depthBuffer: false }));
const sh = (fs, un, o = {}) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u;' + fs, uniforms: un, depthTest: false, depthWrite: false, ...o }));
const ekle = sh('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(12.))*k,1.);}', { a: { value: kareRT.texture }, k: { value: 1 } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true });
const esik = sh('uniform sampler2D a;void main(){vec3 c=texture2D(a,u).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(min(c,vec3(6.))*smoothstep(.8,1.8,l),1.);}', { a: { value: top.texture } });
const bula = sh('uniform sampler2D a;uniform vec2 d;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-14;i<=14;i++){float w=exp(-float(i*i)/70.);c+=texture2D(a,u+d*float(i)).rgb*w;s+=w;}gl_FragColor=vec4(c/s,1.);}', { a: { value: null }, d: { value: new THREE.Vector2() } });
export const film = { poz: { value: 1 }, vin: { value: .45 }, gren: { value: .03 }, bloom: { value: .4 } };
const son = sh(`uniform sampler2D a,b;uniform float poz,vin,gren,bloom,t;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 ac(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.432951)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.);}
void main(){vec2 q=u-.5;vec3 c=texture2D(a,u).rgb+texture2D(b,u).rgb*bloom;c*=poz*(1.-vin*smoothstep(.15,.95,length(q*vec2(1.,1.15))*1.35));c=pow(ac(c*1.5),vec3(1./2.2));c+=(h(gl_FragCoord.xy+fract(t*7.13)*917.)-.5)*gren*(1.-.6*c);gl_FragColor=vec4(c,1.);}`, { a: { value: top.texture }, b: { value: yar[0].texture }, t: { value: 0 }, ...film });
const hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export const ayar = { n: 8, diyafram: .012, odak: 1 }, isik = []; // isik: {o: ışık, p: konum, r: alan yarıçapı}
export const bak = (p, h, fov = 24) => { camera.position.set(...p); camera.fov = fov; camera.up.set(0, 1, 0); camera.lookAt(...h); camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); };
export function ciz(t) {
  const N = ayar.n, p0 = camera.position.clone(), q0 = camera.quaternion.clone(), X = V(1, 0, 0).applyQuaternion(q0), Y = V(0, 1, 0).applyQuaternion(q0), F = p0.clone().addScaledVector(V(0, 0, -1).applyQuaternion(q0), ayar.odak), m = new THREE.Matrix4();
  renderer.setClearColor(0, 1); renderer.setRenderTarget(top); renderer.clear();
  for (let i = 1; i <= N; i++) {
    if (ayar.alt) ayar.alt((i - .5) / N); // hareket bulanıklığı: sahne alt örneğin zamanına taşınır
    const r = Math.sqrt(hal(i, 2)) * ayar.diyafram, a = hal(i, 3) * 6.2832;
    camera.position.copy(p0).addScaledVector(X, r * Math.cos(a)).addScaledVector(Y, r * Math.sin(a)); camera.quaternion.setFromRotationMatrix(m.lookAt(camera.position, F, Y)); camera.setViewOffset(RW, RH, hal(i, 5) - .5, hal(i, 7) - .5, RW, RH); camera.updateMatrixWorld(true);
    for (const L of isik) L.o.position.set(L.p.x + (hal(i, 3) - .5) * 2 * L.r, L.p.y + (hal(i, 5) - .5) * 2 * L.r, L.p.z + (hal(i, 7) - .5) * 2 * L.r);
    renderer.autoClear = true; renderer.setRenderTarget(kareRT); renderer.render(scene, camera);
    renderer.autoClear = false; ekle.material.uniforms.k.value = 1 / N; renderer.setRenderTarget(top); ekle.render(renderer);
  }
  camera.clearViewOffset(); camera.position.copy(p0); camera.quaternion.copy(q0); camera.updateMatrixWorld(true);
  renderer.setRenderTarget(yar[0]); esik.render(renderer);
  for (const g of [1.4, 2.8]) for (const [s, d, x, y] of [[0, 1, g * 4 / W, 0], [1, 0, 0, g * 4 / H]]) { bula.material.uniforms.a.value = yar[s].texture; bula.material.uniforms.d.value.set(x, y); renderer.setRenderTarget(yar[d]); bula.render(renderer); }
  son.material.uniforms.t.value = t; renderer.setRenderTarget(null); son.render(renderer);
}

// ── tipografi ──
export const cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); export const c = cv.getContext('2d');
export const font = (w, s, ls = 0) => { c.font = `${w} ${s}px "Inter Display", Inter`; c.letterSpacing = ls + 'px'; };
export const metin = (s, x, y, w, px, renk, o = {}) => { c.save(); c.globalAlpha = clamp(o.a ?? 1); font(w, px, o.ls ?? 0); c.textAlign = o.al || 'left'; if (o.golge) { c.shadowColor = o.golge; c.shadowBlur = px * .45; } c.fillStyle = renk; c.fillText(s, x, y); c.restore(); };
const satir = zaman.sahneler.flatMap(s => { const out = []; let cur = []; const L = () => cur.map(w => w.k).join(' ').length; s.kelimeler.forEach((w, i) => { cur.push(w); const n = s.kelimeler[i + 1]; if (!n || /[.:!?]$/.test(w.k) || L() + n.k.length > 21) { out.push(cur); cur = []; } }); return out; });
export function altyazi(t, Y, renk, vurgu, golge) { // kelimeler söylendikçe belirir
  let i = satir.findIndex((p, i) => t >= p[0].a - .06 && (i === satir.length - 1 || t < satir[i + 1][0].a - .06)); if (i < 0) i = 0;
  const p = satir[i], w = p.map(x => x.k.replace(/[,:]$/, '')); font(700, 78, -1.5); const sp = 20, ws = w.map(x => c.measureText(x).width), tot = ws.reduce((a, b) => a + b) + sp * (w.length - 1), k = Math.min(1, 880 / tot); let x = 540 - tot * k / 2;
  w.forEach((s, j) => { const g = clamp((t - p[j].a + .09) / .12), akt = t >= p[j].a - .05 && (j === w.length - 1 || t < p[j + 1].a - .05); metin(s, x, Y + 10 * (1 - g) ** 2, 700, 78 * k, akt ? vurgu : renk, { a: g, ls: -1.5 * k, golge }); x += (ws[j] + sp) * k; });
}
export const proj = v => { const q = v.clone().project(camera); return [(q.x + 1) / 2 * W, (1 - q.y) / 2 * H]; };
export function isaret(txt, v, dx, dy, k, renk) { // ince çizgili anatomi etiketi
  if (k <= 0) return; const [x, y] = proj(v), e = ss(0, .6, k), X = x + dx, Y = y + dy; c.save(); c.strokeStyle = renk; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 9, 0, 7); c.stroke(); c.beginPath(); c.moveTo(x, y); c.lineTo(lerp(x, X, e), lerp(y, Y, e)); c.stroke(); c.restore();
  metin(txt, X + (dx > 0 ? 14 : -14), Y + 13, 600, 42, renk, { al: dx > 0 ? 'left' : 'right', a: k * 2.5 - .9 });
}
export const cikti = (t, q, f) => { ciz(t); c.drawImage(renderer.domElement, 0, 0, W, H); f(); return cv.toDataURL('image/jpeg', q).slice(23); };
export async function basla() { await document.fonts.ready; for (const w of [500, 600, 700]) { font(w, 50); c.fillText('İŞĞ', 0, 0); } window.kare(0); window.hazir = true; }
