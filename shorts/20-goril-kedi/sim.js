// 100 goril - 5000 kedi: her hayvan ayrı hareket eder. Belirlenimci (tohum + ayar aynıysa sonuç aynı); node ve tarayıcıda çalışır.
export const NG = 100, NK = 5000, DT = 1 / 30, YUVA = 14;
export const KOS = 0, ZIPLA = 1, TUTUN = 2, UC = 3, SERSEM = 4, PES = 5;      // kedi durumları
const rast = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// ölçülmüş değerler değil, geniş tutulmuş varsayım aralıkları; her denemede yeniden çekilir
export const ARALIK = { dayanma: [40, 240], vurus: [2, 8], pes: [.25, .9], tirman: [.35, 1.1], yuk: [.3, 1.6] };
export const cek = tohum => { const r = rast(tohum * 7919 + 13), o = {}; for (const k in ARALIK) o[k] = ARALIK[k][0] + (ARALIK[k][1] - ARALIK[k][0]) * r(); return o; };
export class Sim {
  constructor(tohum, ayar) {
    this.r = rast(tohum); this.a = ayar; this.t = 0; const r = this.r, F = n => new Float32Array(n);
    Object.assign(this, { gx: F(NG), gz: F(NG), gy: F(NG), gv: F(NG), gF: F(NG), gE: F(NG), gBoy: F(NG), gVur: F(NG).fill(-9), gYon: new Int8Array(NG).fill(1), gSil: F(NG).fill(-9), gPes: F(NG).fill(1e9), gHed: new Int32Array(NG).fill(-1), gYuk: new Int32Array(NG), yuva: new Int32Array(NG * YUVA).fill(-1),
      kx: F(NK), ky: F(NK), kz: F(NK), kvx: F(NK), kvy: F(NK), kvz: F(NK), ka: F(NK), kF: F(NK), kD: new Uint8Array(NK), kT: F(NK), kG: new Int32Array(NK).fill(-1), kS: new Int32Array(NK).fill(-1), kDon: F(NK), kHiz: F(NK), kBas: F(NK) });
    for (let i = 0; i < NG; i++) { this.gx[i] = (i % 25 - 12) * 2.5 + (r() - .5); this.gz[i] = -14 - (i / 25 | 0) * 2.8 + (r() - .5); this.gE[i] = .85 + .3 * r(); this.gBoy[i] = .93 + .14 * r(); this.gF[i] = r(); }
    for (let i = 0; i < NK; i++) { this.kx[i] = (i % 100 - 49.5) * .66 + (r() - .5) * .5; this.kz[i] = 14 + (i / 100 | 0) * .62 + (r() - .5) * .5; this.ka[i] = Math.PI; this.kF[i] = r(); this.kHiz[i] = 7 + 3.5 * r(); this.kBas[i] = r() * .9; }
    this.gorilKalan = NG; this.kediKalan = NK; this.gr = new Map();
  }
  birak(k) { const g = this.kG[k]; if (g >= 0) { this.yuva[g * YUVA + this.kS[k]] = -1; this.gYuk[g]--; this.kG[k] = this.kS[k] = -1; } }
  savur(k, a, g) { this.birak(k); const r = this.r, v = 4 + 5 * r(); this.kD[k] = UC; this.kvx[k] = Math.sin(a) * v; this.kvz[k] = Math.cos(a) * v; this.kvy[k] = 3 + 4 * r(); this.ky[k] = Math.max(this.ky[k], .4); this.kDon[k] = (r() - .5) * 16; this.kT[k] = g; }
  adim() {
    const { r, a, gx, gz, gy, gE, kx, ky, kz, kD } = this, t = this.t, H = 2, G = this.gr; G.clear(); const an = (x, z) => (Math.floor(x / H) + 500) * 1000 + Math.floor(z / H) + 500;
    for (let k = 0; k < NK; k++) if (kD[k] === KOS || kD[k] === ZIPLA) { const h = an(kx[k], kz[k]); const l = G.get(h); l ? l.push(k) : G.set(h, [k]); }
    const cevre = (x, z, R, f) => { for (let i = Math.floor((x - R) / H); i <= Math.floor((x + R) / H); i++) for (let j = Math.floor((z - R) / H); j <= Math.floor((z + R) / H); j++) { const l = G.get((i + 500) * 1000 + j + 500); if (l) for (const k of l) f(k); } };
    // ── goriller ──
    for (let g = 0; g < NG; g++) {
      if (gE[g] <= 0) continue;
      let ax = 0, az = 0, n = 0; cevre(gx[g], gz[g], 3, k => { const dx = kx[k] - gx[g], dz = kz[k] - gz[g], d = Math.hypot(dx, dz); if (d < 3) { ax += dx / (d + .3); az += dz / (d + .3); n++; } });
      if (n < 3) { let h = this.gHed[g]; if (h < 0 || kD[h] >= UC || r() < .02) { let b = 1e9; h = -1; for (let q = 0; q < 60; q++) { const k = r() * NK | 0; if (kD[k] < TUTUN) { const d = (kx[k] - gx[g]) ** 2 + (kz[k] - gz[g]) ** 2; if (d < b) { b = d; h = k; } } } this.gHed[g] = h; } if (h >= 0) { ax = kx[h] - gx[g]; az = kz[h] - gz[g]; } }
      const mes = Math.hypot(ax, az), vuruyor = t - this.gVur[g] < .55, sil = t - this.gSil[g] < .9; let hiz = 0;
      if (mes > .01) { const h = Math.atan2(ax, az); let d = h - gy[g]; d = Math.atan2(Math.sin(d), Math.cos(d)); gy[g] += Math.max(-5 * DT, Math.min(5 * DT, d)); if (!vuruyor && !sil) hiz = n < 3 ? 6.5 * (.35 + .65 * gE[g]) * Math.max(.2, Math.cos(d)) * Math.min(1, t / 1.5) : 1.1; }
      this.gv[g] += (hiz - this.gv[g]) * .15; gx[g] += Math.sin(gy[g]) * this.gv[g] * DT; gz[g] += Math.cos(gy[g]) * this.gv[g] * DT; this.gF[g] += this.gv[g] * DT / 1.9;
      for (let q = 0; q < NG; q++) if (q !== g) { const dx = gx[g] - gx[q], dz = gz[g] - gz[q], d = Math.hypot(dx, dz); if (d < 1.7 && d > .001) { gx[g] += dx / d * (1.7 - d) * .2; gz[g] += dz / d * (1.7 - d) * .2; } }
      gE[g] -= DT / a.dayanma * (.25 + .5 * Math.min(1, this.gv[g] / 6) + this.gYuk[g] / YUVA * a.yuk);
      if (!sil && n > 0 && t - this.gVur[g] > .75 + .9 * (1 - gE[g]) + .25 * r()) { this.gVur[g] = t; this.gYon[g] *= -1; gE[g] -= .55 / a.dayanma; }
      if (vuruyor && t - this.gVur[g] >= .2 && t - this.gVur[g] < .2 + DT * 1.01) { let q = Math.round(a.vurus * (.45 + .55 * gE[g]) + r() - .5); const ad = []; cevre(gx[g], gz[g], 2.1, k => { const dx = kx[k] - gx[g], dz = kz[k] - gz[g], d = Math.hypot(dx, dz); if (d < 2.1 && Math.cos(Math.atan2(dx, dz) - gy[g]) > .1) ad.push([d, k]); }); ad.sort((p, q) => p[0] - q[0]); for (const [, k] of ad.slice(0, q)) this.savur(k, gy[g] - this.gYon[g] * .7 + (r() - .5) * .9, 1); }
      if (!vuruyor && this.gYuk[g] > 4 && t - this.gSil[g] > 3 + 3 * (1 - gE[g]) + r()) { this.gSil[g] = t; gE[g] -= 1.2 / a.dayanma; }
      if (sil && r() < .10 * (.3 + .7 * gE[g]) * 2) { const s = r() * YUVA | 0, k = this.yuva[g * YUVA + s]; if (k >= 0) this.savur(k, r() * 6.283, .5); }
      if (gE[g] <= 0) { this.gPes[g] = t; this.gorilKalan--; this.gv[g] = 0; }
    }
    // ── kediler ──
    for (let k = 0; k < NK; k++) {
      const D = kD[k];
      if (D === KOS) {
        if (t < this.kBas[k]) continue; let b = 1e9, g = -1; for (let q = 0; q < NG; q++) if (gE[q] > 0) { const d = (gx[q] - kx[k]) ** 2 + (gz[q] - kz[k]) ** 2 + (this.gYuk[q] > 9 ? 12 : 0); if (d < b) { b = d; g = q; } }
        if (g < 0) { this.kvx[k] *= .9; this.kvz[k] *= .9; kx[k] += this.kvx[k] * DT; kz[k] += this.kvz[k] * DT; continue; }
        const dx = gx[g] - kx[k], dz = gz[g] - kz[k], d = Math.hypot(dx, dz) + 1e-4, R = 1.15 + (k % 7) * .12; let vx, vz, v = this.kHiz[k];
        if (d > R + 1) { vx = dx / d * v; vz = dz / d * v; } else { const s = k & 1 ? 1 : -1, c = (d - R) * 3; v = 2.2; vx = dx / d * c - dz / d * s * v; vz = dz / d * c + dx / d * s * v; }
        const h = G.get(an(kx[k], kz[k])); if (h) for (let q = 0; q < Math.min(h.length, 10); q++) { const m = h[(q * 7 + k) % h.length]; if (m !== k) { const ex = kx[k] - kx[m], ez = kz[k] - kz[m], e = Math.hypot(ex, ez); if (e < .42 && e > 1e-4) { vx += ex / e * (.42 - e) * 14; vz += ez / e * (.42 - e) * 14; } } }
        this.kvx[k] += (vx - this.kvx[k]) * .2; this.kvz[k] += (vz - this.kvz[k]) * .2; kx[k] += this.kvx[k] * DT; kz[k] += this.kvz[k] * DT; const s = Math.hypot(this.kvx[k], this.kvz[k]); this.kF[k] += s * DT / .95; if (s > .3) { let q = Math.atan2(this.kvx[k], this.kvz[k]) - this.ka[k]; q = Math.atan2(Math.sin(q), Math.cos(q)); this.ka[k] += q * .25; }
        if (d < 1.9 && this.gYuk[g] < YUVA && r() < a.tirman * DT) { let s = r() * YUVA | 0; for (let q = 0; q < YUVA && this.yuva[g * YUVA + s] >= 0; q++) s = (s + 1) % YUVA; if (this.yuva[g * YUVA + s] < 0) { this.yuva[g * YUVA + s] = k; this.kG[k] = g; this.kS[k] = s; this.gYuk[g]++; kD[k] = ZIPLA; this.kT[k] = t; } }
      } else if (D === ZIPLA) { if (t - this.kT[k] > .35) kD[k] = TUTUN; if (gE[this.kG[k]] <= 0) kD[k] = TUTUN; }
      else if (D === UC) { this.kvy[k] -= 9.8 * DT; kx[k] += this.kvx[k] * DT; ky[k] += this.kvy[k] * DT; kz[k] += this.kvz[k] * DT; if (ky[k] <= 0) { ky[k] = 0; this.ka[k] = Math.atan2(this.kvx[k], this.kvz[k]); if (r() < a.pes * this.kT[k]) { kD[k] = PES; this.kediKalan--; const d = Math.hypot(kx[k], kz[k]) + .1; this.kvx[k] = kx[k] / d; this.kvz[k] = kz[k] / d; } else kD[k] = SERSEM; this.kT[k] = t; } }
      else if (D === SERSEM) { if (t - this.kT[k] > .8) { kD[k] = KOS; this.kvx[k] = this.kvz[k] = 0; } }
      else if (D === PES) { const u = t - this.kT[k]; if (u > .9) { const v = Math.min(1, (u - .9) * 2) * this.kHiz[k] * .8; kx[k] += this.kvx[k] * v * DT; kz[k] += this.kvz[k] * v * DT; this.kF[k] += v * DT / .95; this.ka[k] = Math.atan2(this.kvx[k], this.kvz[k]); } }
    }
    this.t += DT;
  }
  get bitti() { return this.gorilKalan === 0 || this.kediKalan === 0 || this.t > 1500; }
}
