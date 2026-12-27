"""Son cümleye ağır çekim + yankı + bas: build/s2.mp4 -> marti-sami-simidin-kalani.mp4"""
import subprocess, sys, json, numpy as np
C = {"S": "build/s2.mp4", "cikti": "marti-sami-simidin-kalani.mp4", "A": 5.88, "B": 7.40, "Y0": 6.80, "M0": 7.17, "HIZ": .76, "KUY": 2.7, "son": 7.95, "z": [1.10, 1.32], "renk": ",eq=contrast=1.07:saturation=.86:brightness=.02,vignette=PI/6", "kuyruk_ses": 0, "odak": .30} | (json.loads(sys.argv[1]) if len(sys.argv) > 1 else {})
SR = 48000; S = C["S"]; A, B, Y0, M0, HIZ, KUY = (C[k] for k in ("A", "B", "Y0", "M0", "HIZ", "KUY")); fps = 24; ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, capture_output=True).stdout
o = np.frombuffer(ff("-i", S, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"), np.float32).reshape(-1, 2).astype(float); dl = (B - A) / HIZ; T = A + dl + KUY; n = int(T * SR); m = np.zeros((n, 2)); tt = lambda d: np.arange(int(d * SR)) / SR
def al(a, b, h): k = np.arange(int((b - a) / h * SR)) * h + a * SR; return np.stack([np.interp(k, np.arange(len(o)), o[:, c]) for c in (0, 1)], 1)   # kaset gibi yavaşlat: hem ağır hem kalın
def ag(a, b, h, p=.95):   # h: hız, p: perde (1 = özgün ton)
    x = al(a, b, p); x.astype(np.float32).tofile("build/ag.f32"); r_ = h / p; f = f"atempo={r_}" if r_ >= .5 else f"atempo=.5,atempo={r_ / .5}"
    y = np.frombuffer(ff("-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "build/ag.f32", "-af", f, "-f", "f32le", "-"), np.float32).reshape(-1, 2).astype(float); return y
def bant(x, lo, hi): F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)[:, None]; return np.fft.irfft(F / (1 + (f / hi) ** 4) * (1 - 1 / (1 + (f / lo) ** 4)), len(x), axis=0)
def koy(x, t, g=1): i = int(t * SR); x = x[:n - i]; m[i:i + len(x)] += x * g
def yumus(x, a=.012, b=.05): q, w = int(a * SR), int(b * SR); x = x.copy(); x[:q] *= np.linspace(0, 1, q)[:, None]; x[-w:] *= np.linspace(1, 0, w)[:, None]; return x
bas = o[:int((A + .02) * SR)].copy(); bas[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))[:, None]; koy(bas, 0); koy(yumus(ag(A, B, HIZ), .02, .06), A)
son = A + dl; e = np.zeros((n, 2)); sv = m; m = e
for t, a, b, h, g, hi in ((.34, Y0, B, .94, .62, 3400), (1.18, M0, B, .93, .85, 3000), (1.60, M0, B, .92, .66, 2500), (2.02, M0, B, .91, .48, 2000)): koy(yumus(bant(ag(a, b, .78, h), 170, hi)), son + t, g)
koy(yumus(bant(ag(Y0, B, HIZ), 170, 3200)), A + (Y0 - A) / HIZ + .19, .22); m = sv; r = np.random.default_rng(3); q = tt(2.6); ir = r.standard_normal((len(q), 2)) * np.exp(-q * 2.3)[:, None] * np.minimum(1, q / .03)[:, None]; ir = bant(ir, 160, 2600); ir /= np.sqrt((ir ** 2).sum(0)); N = n + len(q); src = e * 1.0; i = int(A * SR); src[i:int(son * SR)] += m[i:int(son * SR)] * .35; w = np.fft.irfft(np.fft.rfft(src, N, axis=0) * np.fft.rfft(ir, N, axis=0), N, axis=0)[:n]; m += e + w * .55
def bom(t, g, d=1.7): x = tt(d); y = np.sin(2 * np.pi * (41 * x + 62 * .05 * (1 - np.exp(-x / .05)))) * np.exp(-x * 2.6) + .45 * np.sin(2 * np.pi * (82 * x + 90 * .03 * (1 - np.exp(-x / .03)))) * np.exp(-x * 6); y += bant(r.standard_normal((len(x), 1)), 60, 700)[:, 0] * np.exp(-x * 22) * 1.2; koy(np.tanh(y * 1.6)[:, None] * np.ones(2), t, g)
bom(A - .02, .20, 1.0); bom(son + .03, .46)
f = tt(.5); u = f / .5; koy((bant(r.standard_normal((len(f), 1)), 150, 1400)[:, 0] * u ** 2.2)[:, None] * np.ones(2), A - .5, .16)
if C['kuyruk_ses']: koy(yumus(ag(B, C['son'], (C['son'] - B) / KUY, 1), .08, .3), son - .04, C['kuyruk_ses'])
hv = al(3.2, 4.8, 1) if not C['kuyruk_ses'] else al(2.0, 2.7, 1); i = int(son * SR)
while i < n: p = yumus(hv, .25, .25); k = min(len(p), n - i); m[i:i + k] += p[:k] * .7; i += len(p) - int(.25 * SR)
m *= np.minimum(1, (T - np.arange(n) / SR) / .35)[:, None]; (np.tanh(m * .8)).astype(np.float32).tofile("build/ye.f32")
# görüntü
def parca(ad, a, b, yavas, kare, z0, z1): ff("-ss", str(a), "-t", str(b - a), "-i", S, "-vf", f"setpts=(PTS-STARTPTS)*{yavas}" + (",minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" if yavas > 1 else ",fps=24") + f",tpad=stop_mode=clone:stop=80,scale=2160:3840:flags=lanczos,zoompan=z='{z0}+({z1}-{z0})*(1-pow(1-min(on/{kare},1),2))':x='iw*.50-iw/zoom*.50':y='ih*{C['odak']}-ih/zoom*{C['odak']}':d=1:s=1080x1920:fps=24,unsharp=5:5:0.6:5:5:0" + (C["renk"] if yavas > 1 else "") + ",setsar=1,format=yuv420p", "-an", "-frames:v", str(kare), "-c:v", "libx264", "-crf", "14", f"build/{ad}.mp4")
k0, k1 = round(A * fps), round(dl * fps); k2 = round(T * fps) - k0 - k1; from concurrent.futures import ThreadPoolExecutor as E
with E(3) as p: list(p.map(lambda q: parca(*q), [("y0", 0, A, 1, k0, 1, 1), ("y1", A, B, 1 / HIZ, k1, 1.0, C["z"][0]), ("y2", B, C["son"], KUY / (C["son"] - B), k2, *C["z"])]))
open("build/y.txt", "w").write("file y0.mp4\nfile y1.mp4\nfile y2.mp4\n"); ff("-f", "concat", "-i", "build/y.txt", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "build/ye.f32", "-af", "loudnorm=I=-14:TP=-1.3:LRA=14,aresample=48000", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{T:.3f}", "-movflags", "+faststart", C["cikti"]); print("cümle", A, "-", round(son, 2), "toplam", round(T, 2))
