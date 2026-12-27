"""Ses + deniz + video: 4 seçenek"""
import json, numpy as np, subprocess; SR = 48000; ZM = json.load(open('build/zaman2.json')); T = ZM['T']; n = int(T * SR); R = np.load("build/konus.npy", allow_pickle=True).item(); den = np.fromfile("build/ses.f32", np.float32).reshape(-1, 2)[:n]; r = np.random.default_rng(4); m = int(1.5 * SR); tt = np.arange(m) / SR
ir = np.stack([r.standard_normal(m), r.standard_normal(m)], 1) * np.exp(-tt * 4.2)[:, None] * np.minimum(1, tt / .02)[:, None]; F = np.fft.rfft(ir, axis=0); f = np.fft.rfftfreq(m, 1 / SR)[:, None]; ir = np.fft.irfft(F / (1 + (f / 3200) ** 2) * (f > 180), m, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
P = []
for k, (ad, L) in enumerate(zip("1-kadin 2-kadin 3-erkek 4-erkek".split(), R.values())):
    v = np.zeros(n)
    for t0, x in zip([q[0] for q in ZM['z']], L): i = int(t0 * SR); x = x[:n - i]; v[i:i + len(x)] += x
    N = n + m; w = np.stack([np.fft.irfft(np.fft.rfft(v, N) * np.fft.rfft(ir[:, c], N), N)[:n] for c in (0, 1)], 1); e = np.convolve(np.abs(v), np.ones(9600) / 9600, "same"); d = 1 - .45 * np.clip(e / .04, 0, 1); y = v[:, None] + w * .17 + den * .42 * d[:, None]; (y * .9).astype(np.float32).tofile(f"build/y{k}.f32")
    P.append(subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-i", "build/gorsel.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"build/y{k}.f32", "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"balik-uzun-{ad}.mp4"]))
print([p.wait() for p in P])
