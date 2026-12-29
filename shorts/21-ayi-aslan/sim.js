// 1000 ayı - 1000 aslan: her hayvan ayrı hareket eder, belirlenimci. 0-999 ayı, 1000-1999 aslan.
export const N = 1000, DT = 1 / 30;
const rast = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// ölçüm değil varsayım aralıkları (ağırlıklar hariç): kilo başına darbe gücü iki tarafta aynı aralıktan çekilir
export const ARALIK = { ayiKg: [180, 330], aslanKg: [160, 220], ayiGuc: [.7, 1.3], aslanGuc: [.7, 1.3], suru: [0, .6], ayiTempo: [.95, 1.35], aslanTempo: [.8, 1.15], dayanma: [60, 180] };
export const cek = t => { const r = rast(t * 7919 + 13), o = {}; for (const k in ARALIK) o[k] = ARALIK[k][0] + (ARALIK[k][1] - ARALIK[k][0]) * r(); return o; };
export const yerlesim = (i, r1, r2) => { const j = i % N, y = i < N ? -1 : 1; return [(j % 40 - 19.5) * 2.5 + (r1 - .5) * .9, y * (16 + (j / 40 | 0) * 3.1 + (r2 - .5) * .9)]; };
export class Sim {
  constructor(tohum, a) { const r = this.r = rast(tohum), F = () => new Float32Array(2 * N); this.a = a; this.t = 0; Object.assign(this, { x: F(), z: F(), y: F(), v: F(), F: F(), can: F(), boy: F(), kg: F(), vur: F().fill(-9), yer: F().fill(-9), dus: F().fill(1e9), tur: new Uint8Array(2 * N), hed: new Int32Array(2 * N).fill(-1), sal: new Int16Array(2 * N), bek: F() }); this.kal = [N, N]; this.gr = new Map();
    for (let i = 0; i < 2 * N; i++) { [this.x[i], this.z[i]] = yerlesim(i, r(), r()); const A = i < N; this.y[i] = A ? 0 : Math.PI; const q = .85 + .3 * r(); this.kg[i] = (A ? a.ayiKg : a.aslanKg) * q; this.can[i] = 1; this.boy[i] = Math.cbrt(this.kg[i] / (A ? 250 : 190)); this.F[i] = r(); this.bek[i] = r() * .5; } }
  adim() {
    const { r, a, x, z, y, v, can, hed, G = this.gr } = this, t = this.t, H = 4; G.clear(); const an = (p, q) => (Math.floor(p / H) + 500) * 1000 + Math.floor(q / H) + 500; for (let i = 0; i < 2 * N; i++) if (can[i] > 0) { const h = an(x[i], z[i]), l = G.get(h); l ? l.push(i) : G.set(h, [i]); }
    this.sal.fill(0); for (let i = 0; i < 2 * N; i++) if (can[i] > 0 && hed[i] >= 0 && can[hed[i]] > 0 && Math.hypot(x[i] - x[hed[i]], z[i] - z[hed[i]]) < 3) this.sal[hed[i]]++;
    const yor = Math.max(.35, 1 - t / a.dayanma * .5);
    for (let i = 0; i < 2 * N; i++) { if (can[i] <= 0) continue; const A = i < N, o = A ? N : 0; let h = hed[i];
      if (h < 0 || can[h] <= 0 || r() < .03) { let b = 1e9, e = -1; for (let q = -2; q <= 2; q++) for (let w = -2; w <= 2; w++) { const l = G.get(an(x[i] + q * H, z[i] + w * H)); if (l) for (const k of l) if ((k < N) !== A) { const d = Math.hypot(x[k] - x[i], z[k] - z[i]) + (this.sal[k] > 3 ? 5 : 0); if (d < b) { b = d; e = k; } } } if (e < 0) for (let q = 0; q < 50; q++) { const k = o + (r() * N | 0); if (can[k] > 0) { const d = Math.hypot(x[k] - x[i], z[k] - z[i]); if (d < b) { b = d; e = k; } } } if (e < 0) for (let k = o; k < o + N; k++) if (can[k] > 0) { e = k; break; } hed[i] = h = e; }
      if (h < 0) { v[i] *= .9; continue; } const dx = x[h] - x[i], dz = z[h] - z[i], d = Math.hypot(dx, dz) + 1e-4; let f = Math.atan2(dx, dz) - y[i]; f = Math.atan2(Math.sin(f), Math.cos(f)); y[i] += Math.max(-6 * DT, Math.min(6 * DT, f)); const sars = t - this.yer[i] < .3;
      const M = 2.15, hiz = t < this.bek[i] || sars ? 0 : d > M ? Math.min(1, (d - M) * .8 + .1) * (A ? 9.5 : 11) * (.5 + .5 * yor) * Math.max(.25, Math.cos(f)) : 0; v[i] += (hiz - v[i]) * .12; x[i] += Math.sin(y[i]) * v[i] * DT; z[i] += Math.cos(y[i]) * v[i] * DT; this.F[i] += v[i] * DT / 3.4;
      for (let q = -1; q <= 1; q++) for (let w = -1; w <= 1; w++) { const l = G.get(an(x[i] + q * H, z[i] + w * H)); if (l) for (const k of l) if (k !== i) { const ex = x[i] - x[k], ez = z[i] - z[k], e = Math.hypot(ex, ez), R = (k < N) === A ? 1.45 : 1.75; if (e < R && e > 1e-3) { x[i] += ex / e * (R - e) * .22; z[i] += ez / e * (R - e) * .22; } } }
      const T = (A ? a.ayiTempo : a.aslanTempo) / (.5 + .5 * yor); if (d < 2.7 && Math.abs(f) < .7 && t - this.vur[i] > T * (.8 + .4 * r())) { this.vur[i] = t; this.tur[i] = r() * 3; }
      if (t - this.vur[i] >= .3 && t - this.vur[i] < .3 + DT * 1.01 && d < 3.1 && can[h] > 0) { const g = (A ? a.ayiGuc : a.aslanGuc) * (A ? 1 : 1 + a.suru * Math.min(1, (this.sal[h] - 1) / 2)) * this.kg[i] / this.kg[h] * .05 * (.4 + 1.2 * r()) * yor; can[h] -= g; this.yer[h] = t; const it = .22 * this.kg[i] / this.kg[h]; x[h] += dx / d * it; z[h] += dz / d * it; if (can[h] <= 0) { this.dus[h] = t; v[h] = 0; this.kal[h < N ? 0 : 1]--; } } }
    this.t += DT; }
  get bitti() { return !this.kal[0] || !this.kal[1] || this.t > 900; }
}
