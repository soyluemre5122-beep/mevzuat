"""Deniz sesi (sentez): başta sert, sonda durgun + çok hafif akor"""
import json, os, numpy as np; os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; ZM = json.load(open('build/zaman2.json')); T = ZM['T']; n = int(T * SR); t = np.arange(n) / SR; r = np.random.default_rng(11)
def bant(lo, hi, m=n): F = np.fft.rfft(r.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); F *= (f / 200 + .3) ** -.55 / np.sqrt(1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / lo) ** 4)); y = np.fft.irfft(F, m); return y / y.std()
sak = np.clip((t - ZM['z'][2][0]) / (ZM['z'][-1][0] - ZM['z'][2][0]), 0, 1); sak = sak * sak * (3 - 2 * sak); L, R = np.zeros(n), np.zeros(n)
for t0, d, g, pan in [(-1.4 + 3.05 * i, 5.0 + .25 * (i % 3), 1.1 - .6 * min(1, max(0, (3.05 * i - 6) / (T - 12))), [.35, .7, .42, .62, .3][i % 5]) for i in range(int((T + 1) / 3.05))]:
    u = (t - t0) / d; e = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1) ** .62) ** 2.2, 0); kop = np.where((u > 0) & (u < 1), np.clip((u - .28) / .12, 0, 1) * np.exp(-np.clip(u - .4, 0, 9) * 5), 0); y = bant(60, 900) * e * .9 + bant(900, 7000) * kop * .28; L += y * g * np.sqrt(1 - pan); R += y * g * np.sqrt(pan)
z = bant(40, 260) * .32 * (1.15 - .5 * sak); w = bant(300, 1400) * .10 * (1 - sak) * (1 + .5 * np.sin(2 * np.pi * .23 * t)); L += z + w; R += np.roll(z, 900) + np.roll(w, 1300)
pad = sum(a * np.sin(2 * np.pi * f * t * (1 + q) + p) for f, a in ((110, 1), (164.81, .8), (220, .6), (277.18, .42), (329.63, .35)) for q, p in ((-.0012, 0), (.0013, 1.7))) * .055 * np.clip((t - ZM['z'][-2][0] + 3) / 6, 0, 1) ** 1.5; L += pad; R += np.roll(pad, 400)
x = np.stack([L, R], 1) * np.minimum(1, np.minimum(t / .05 + .5, (T - t) / .7))[:, None]; x = np.tanh(x / np.abs(x).max() * 1.4) * .5; x.astype(np.float32).tofile("build/ses.f32")
