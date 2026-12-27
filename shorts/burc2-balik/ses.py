"""Deniz sesi (sentez): başta sert, sonda durgun + çok hafif akor"""
import numpy as np; SR = 48000; T = 13.5; n = int(T * SR); t = np.arange(n) / SR; r = np.random.default_rng(11)
def bant(lo, hi, m=n): F = np.fft.rfft(r.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); F *= (f / 200 + .3) ** -.55 / np.sqrt(1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / lo) ** 4)); y = np.fft.irfft(F, m); return y / y.std()
sak = np.clip((t - 5) / 6.5, 0, 1); sak = sak * sak * (3 - 2 * sak); L, R = np.zeros(n), np.zeros(n)
for t0, d, g, pan in [(-1.4, 5.2, 1.1, .35), (1.6, 5.0, 1.0, .7), (4.4, 5.4, .85, .4), (7.3, 5.8, .62, .62), (10.0, 6.2, .5, .45)]:
    u = (t - t0) / d; e = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1) ** .62) ** 2.2, 0); kop = np.where((u > 0) & (u < 1), np.clip((u - .28) / .12, 0, 1) * np.exp(-np.clip(u - .4, 0, 9) * 5), 0); y = bant(60, 900) * e * .9 + bant(900, 7000) * kop * .28; L += y * g * np.sqrt(1 - pan); R += y * g * np.sqrt(pan)
z = bant(40, 260) * .32 * (1.15 - .5 * sak); w = bant(300, 1400) * .10 * (1 - sak) * (1 + .5 * np.sin(2 * np.pi * .23 * t)); L += z + w; R += np.roll(z, 900) + np.roll(w, 1300)
pad = sum(a * np.sin(2 * np.pi * f * t * (1 + q) + p) for f, a in ((110, 1), (164.81, .8), (220, .6), (277.18, .42), (329.63, .35)) for q, p in ((-.0012, 0), (.0013, 1.7))) * .055 * np.clip((t - 6) / 4.5, 0, 1) ** 1.5; L += pad; R += np.roll(pad, 400)
x = np.stack([L, R], 1) * np.minimum(1, np.minimum(t / .05 + .5, (T - t) / .7))[:, None]; x = np.tanh(x / np.abs(x).max() * 1.4) * .5; x.astype(np.float32).tofile("burc2-balik/build/ses.f32")
