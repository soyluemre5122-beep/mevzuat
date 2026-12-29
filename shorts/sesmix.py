"""Müzik + efekt sentezi (telifsiz, sıfırdan üretilir) ve son birleştirme.  python3 sesmix.py <bölüm> <çıktı.mp4>"""
import json, os, subprocess, sys
import numpy as np
SR = 48000; ep, dst = sys.argv[1:3]; b = os.path.join(ep, "build")
Z = json.load(open(f"{b}/zaman.json")); M = json.load(open(f"{b}/meta.json")); S = {s["id"]: s for s in Z["sahneler"]}
v = np.fromfile(f"{b}/ses.f32", np.float32).astype(float); N = len(v); T = N / SR; rng = np.random.default_rng(3)
def add(buf, x, t, g=1.0):   # döngüsel ekle: kuyruklar başa sarar, döngü pürüzsüz olur
    i = (int(t * SR) + np.arange(len(x))) % N; np.add.at(buf, i, x * g)
tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (f / hi) ** 4) * (1 - 1 / (1 + (f / max(lo, 1)) ** 4)); return np.fft.irfft(F, len(x))
noise = lambda d: rng.standard_normal(int(d * SR))
# müzik
mus = np.zeros(N); mz = json.load(open(f"{ep}/senaryo.json")).get("muzik", {}); beats = 4 * round(T * mz.get("bpm", 118) / 60 / 4); q = T / beats; bars = beats // 4
ch = [(45, [57, 60, 64, 67]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]
if "kok" in mz: ch = [(r, [r + 12, r + 15 if i < 2 else r + 16, r + 19, r + 24]) for i, r in enumerate(mz["kok"])]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d, br): x = tt(d); return sum(np.sin(2 * np.pi * f * k * x) / k * np.exp(-x * (br + 3 * k)) for k in range(1, 7)) * np.minimum(1, x / .004)
for br in range(bars):
    r, c = ch[br % 4]
    if mz.get("tarz") == "hayal":   # davulsuz, uzun akor + çan arpeji
        x = tt(4 * q + 1.2); e = np.minimum(1, np.minimum(x / 1.1, (x[-1] - x) / 1.2)); add(mus, sum(np.sin(2 * np.pi * hz(m) * x * (1 + d) + 2 * np.sin(2 * np.pi * .13 * x)) / (1 + .02 * max(0, m - 55)) for m in [r, *c] for d in (-.002, 0, .002)) * e, br * 4 * q, .05)
        for i, k in enumerate([0, 2, 3, 1, 3, 2]): x = tt(2.4); f = hz(c[k] + 12); add(mus, (np.sin(2 * np.pi * f * x) + .35 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 5)) * np.exp(-x * 2.2) * np.minimum(1, x / .004), (br * 4 + i * .667) * q, .085)
        continue
    for e in range(8): add(mus, pluck(hz(r - 0), .3, 5), (br * 4 + e * .5) * q, .30 if e % 2 == 0 else .2)
    for e, k in enumerate([0, 2, 1, 3, 2, 1, 3, 2]): add(mus, pluck(hz(c[k] + 12), .5, 6), (br * 4 + e * .5) * q, .075)
    x = tt(4 * q); add(mus, sum(np.sin(2 * np.pi * hz(m) * x * (1 + d)) for m in c for d in (-.0015, .0015)) * np.maximum(0, np.sin(np.pi * x / x[-1])) ** .5, br * 4 * q, .016)
    for bt in range(4):
        x = tt(.22); add(mus, np.sin(2 * np.pi * (48 * x + 90 * .03 * (1 - np.exp(-x / .03)))) * np.exp(-x * 16), (br * 4 + bt) * q, .42)
        h = band(noise(.05), 6000, 16000) * np.exp(-tt(.05) * 90); add(mus, h, (br * 4 + bt + .5) * q, .11)
# efektler
fx = np.zeros(N)
def boom(g, t, d=.5, f0=46):
    x = tt(d); add(fx, (np.sin(2 * np.pi * (f0 * x + 5 * (1 - np.exp(-x / .035)))) * np.exp(-x * 5 / d) + .55 * band(noise(d), 60, 900) * np.exp(-x * 9 / d)) * np.minimum(1, x / .002), t, g)
def whoosh(t, d, lo, hi, g, up=False):
    x = np.linspace(0, 1, int(d * SR)); e = x ** 2 * (1 - x) ** .4 * 2 if up else np.sin(np.pi * x) ** 1.3; add(fx, band(noise(d), lo, hi) * e, t, g)
if "efektler" in M:   # genel biçim: bölüm kendi efekt listesini verir
    for e in M["efektler"]:
        t, g, d, k = e["t"], e["g"], e.get("d", .3), e["tur"]
        if k == "gecis": whoosh((t - .2) % T, .36, 500, 5000, g)
        elif k == "patlama": boom(g, t, d, 36); add(fx, band(noise(d), 80, 2500) * np.exp(-tt(d) * 5), t, g * .5)
        elif k == "palet": x = tt(.05); add(fx, band(noise(.05), 1500, 6000) * np.exp(-x * 90) + .4 * np.sin(2 * np.pi * 820 * x) * np.exp(-x * 80), t, g * (.8 + .4 * rng.random()))
        elif k == "cinlama": x = tt(.7); add(fx, (np.sin(2 * np.pi * 1318 * x) + .5 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x * 7), t, g)
        elif k == "vizilti": x = tt(d); add(fx, (np.sin(2 * np.pi * (420 * x + 25 * x ** 2)) + .4 * np.sin(2 * np.pi * (843 * x + 50 * x ** 2))) * np.maximum(0, np.sin(np.pi * x / d)) ** .5, t, g)
        elif k == "jet":
            x = tt(d); y = band(noise(d), 70, 700) * 1.6 + band(noise(d), 700, 3200) * .5 + .05 * np.sin(2 * np.pi * 2350 * x)
            add(fx, y * np.minimum(1, np.minimum(x, d - x) / .08 + 1e-6), t, g)
        elif k == "kopma": x = tt(.6); add(fx, sum(np.sin(2 * np.pi * f * x) * np.exp(-x * z) for f, z in ((310, 9), (743, 11), (1290, 14), (2210, 18))) * .5 + band(noise(.6), 1500, 9000) * np.exp(-x * 38), t, g)
        elif k == "ruzgar": x = tt(d); add(fx, band(noise(d), 250, 1900) * (x / d) ** .7 * np.minimum(1, (d - x) / .06), t, g)
        elif k == "surtunme": x = tt(d); add(fx, (band(noise(d), 1800, 6500) + .35 * np.sin(2 * np.pi * (2300 * x - 500 * x ** 2) + 3 * np.sin(2 * np.pi * 37 * x))) * np.minimum(1, np.minimum(x, d - x) / .04 + 1e-6), t, g)
        elif k == "adim": x = tt(.09); add(fx, (np.sin(2 * np.pi * 85 * x) + .5 * band(noise(.09), 150, 1200)) * np.exp(-x * 45), t, g * (.6 + .8 * rng.random()))
        elif k == "tat": x = tt(.12); add(fx, band(noise(.12), 200, 5000) * np.exp(-x * 45) + .7 * np.sin(2 * np.pi * 130 * x) * np.exp(-x * 35), t, g)
        elif k == "emu":   # emunun boğuk davul sesi
            for q in range(3): x = tt(.2); add(fx, np.sin(2 * np.pi * (78 * x + 1.2 * (1 - np.exp(-x * 30)))) * np.minimum(1, x / .012) * np.exp(-x * 14) + .3 * np.sin(2 * np.pi * 156 * x) * np.exp(-x * 20), t + q * .15, g)
        elif k == "miyav":   # f: ses perdesi çarpanı (küçük = dev kedi)
            q = e.get("f", 1); L = .62 / q ** .5; x = tt(L); u = x / L; f0 = 560 * q * (.75 + .5 * np.sin(np.pi * u ** .7)) + 9 * np.sin(2 * np.pi * 6 * x); ph = 2 * np.pi * np.cumsum(f0) / SR
            y = sum(np.sin(ph * n) * (1 / n) * np.exp(-((n * 560 * q - 700 - 900 * np.sin(np.pi * u)) / 1100) ** 2) for n in range(1, 9)); add(fx, y * np.maximum(0, np.sin(np.pi * u)) ** .6, t, g)
        elif k == "hik":   # kısa nefes çekişi + ses tellerinin küt diye kapanması; f: perde çarpanı
            q = e.get("f", 1); x = tt(.13); u = x / .13; ph = 2 * np.pi * np.cumsum(q * (250 + 330 * u ** 1.5)) / SR; y = sum(np.sin(ph * n) / n ** 1.1 for n in range(1, 7)) * u ** .8 + .5 * band(noise(.13), 900, 5000) * u; y *= np.minimum(1, (.13 - x) / .006)
            add(fx, y, t, g); x = tt(.07); add(fx, (np.sin(2 * np.pi * 150 * x) + .5 * band(noise(.07), 200, 2500)) * np.exp(-x * 60), t + .13, g * .9)
        elif k == "marti":   # martı çığlığı; f: perde çarpanı
            q = e.get("f", 1)
            for i, L in enumerate((.34, .2, .2)): x = tt(L); u = x / L; f0 = q * (720 + 620 * np.sin(np.pi * u ** .6) - 180 * u); ph = 2 * np.pi * np.cumsum(f0) / SR; add(fx, sum(np.sin(ph * n + .6 * np.sin(ph * .5)) / n ** .9 for n in range(1, 6)) * np.maximum(0, np.sin(np.pi * u)) ** .5, t + (0, .4, .66)[i], g)
        elif k == "kukre":   # yırtıcı kükremesi: düzensiz gırtlak darbeleri + boğaz rezonansı; f: perde çarpanı
            q = e.get("f", 1); x = tt(d); u = x / d; tit = np.interp(x, np.arange(0, d + .05, .02), rng.standard_normal(len(np.arange(0, d + .05, .02)))); f0 = q * (62 + 46 * np.sin(np.pi * u ** .55) + 7 * tit); ph = np.cumsum(f0) / SR; dar = (1 - ph % 1) ** 5 * (1 + .5 * np.sin(np.pi * ph)); y = dar - dar.mean() + .55 * noise(d) * (.25 + dar)
            y = band(y, 130 * q, 620 * q) * 1.5 + band(y, 700 * q, 1500 * q) * .9 + band(y, 45, 140) * 1.1 + band(y, 2200, 5200) * .25; y = np.tanh(y * 2.6); z = np.minimum(1, u / .12) * np.clip((1 - u) / .45, 0, 1) ** 1.2; add(fx, y * z * .8, t, g); add(fx, band(y * z, 60, 700) * .35, t + .16, g); add(fx, band(y * z, 60, 500) * .2, t + .37, g)
        elif k == "duduk": x = tt(d); add(fx, sum(np.sin(2 * np.pi * h * x) * a for h, a in ((98, 1), (147, .7), (196, .5), (294, .3), (392, .15))) * np.minimum(1, np.minimum(x / .12, (d - x) / .3)), t, g)
        elif k == "mir": x = tt(d); add(fx, band(noise(d), 60, 480) * (.5 + .5 * np.sin(2 * np.pi * 25 * x)) ** 2 * (.7 + .3 * np.sin(2 * np.pi * .8 * x)) * np.minimum(1, np.minimum(x, d - x) / .15 + 1e-6) * 2.2, t, g)
        elif k == "baloncuk": x = tt(.09); add(fx, np.sin(2 * np.pi * (420 * x + 5200 * x ** 2)) * np.exp(-x * 32) * np.minimum(1, x / .003), t, g)
        elif k == "esne":   # f: perde çarpanı
            q = e.get("f", 1); L = 1.35 / q ** .35; x = tt(L); u = x / L; f0 = 175 * q * (1.0 + .28 * np.sin(np.pi * np.clip(u * 1.4, 0, 1)) - .38 * u); ph = 2 * np.pi * np.cumsum(f0) / SR; F1 = (520 + 260 * np.sin(np.pi * u)) * q ** .5
            y = sum(np.sin(ph * n) / n ** .8 * (np.exp(-((n * f0 - F1) / 230) ** 2) + .4 * np.exp(-((n * f0 - 1150 * q ** .5) / 260) ** 2)) for n in range(1, 13)); y += .22 * band(noise(L), 350, 2600) * np.sin(np.pi * u); add(fx, y * np.sin(np.pi * u ** .8) ** .9 * .8, t, g)
        elif k == "motor":
            x = tt(d); f = 34 + 2 * np.sin(2 * np.pi * .4 * x); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(ph * n + n) / n for n in (1, 2, 3, 4, 6)) * (.8 + .2 * np.sin(ph / 2)) + .5 * band(noise(d), 60, 420)
            add(fx, y * np.minimum(1, np.minimum(x, d - x) / .06 + 1e-6), t, g * .3)
else:
    for t, big in M["atesler"]: boom(.42 if big else .20, t, .5 if big else .22)
    for s in Z["sahneler"][1:-1]: whoosh((s["a"] - .22) % T, .36, 500, 5000, .22)
    e = S["emme"]; whoosh(e["a"] + .8, e["b"] - e["a"] - .7, 900, 4500, .16)
    s = S["sikistirma"]; d = s["b"] - s["a"] - .8; x = tt(d); add(fx, np.sin(2 * np.pi * (70 * x + 150 * x ** 2 / (2 * d))) * (x / d) ** 1.5, s["a"] + .8, .11)
    c = M["tCak"]; x = tt(.16); add(fx, np.sign(np.sin(2 * np.pi * 95 * x)) * band(noise(.16), 1800, 9000) * np.exp(-x * 14), c - .1, .38)
    boom(.85, c + .03, 1.1, 38); boom(.55, M["tGaz"], .9, 42)
    z = S["egzoz"]; whoosh(z["a"] + .5, z["b"] - z["a"] - .4, 200, 1800, .26)
# müziği konuşma altında kıs
env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .5 * np.clip(env / .05, 0, 1)
v *= .16 / np.sqrt(np.mean(v[np.abs(v) > .01] ** 2))
mix = v + mus * duck * .23 + fx * (.45 + .3 * duck)
mix = np.tanh(mix * 1.1); assert np.isfinite(mix).all(), "seste geçersiz örnek"; print("tepe", np.abs(mix).max())
mix.astype(np.float32).tofile(f"{b}/mix.f32")
src = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{b}/mix.f32"]
r = subprocess.run(["ffmpeg", *src, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex("{"):]); print(j)
af = f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample={SR},pan=stereo|c0=c0|c1=c0"
if os.path.exists(f"{b}/goruntu.mp4"):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{b}/goruntu.mp4", *src, "-map", "0:v", "-map", "1:a", "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], check=True); print("bitti", dst)
