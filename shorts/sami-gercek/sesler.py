"""Diyalog seslendirme: python3 sesler.py <skeç.json> -> build/<ad>/*.f32 (48k mono)"""
import asyncio, json, os, subprocess, sys
import certifi; certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts, numpy as np
SR = 48000; src = open(os.path.join(os.path.dirname(__file__) or ".", "../seslendir.py")).read(); exec(src[src.index("def catalla"):src.index("t = 0.0; parts")])
J = json.load(open(sys.argv[1])); d = "build/" + J["ad"]; os.makedirs(d, exist_ok=True); F = "aresample=48000,asetrate=44600,aresample=48000,atempo=1.0762"
async def say(m, v, p, h, y): await edge_tts.Communicate(m, v, rate=h, pitch=p).save(y)
async def hepsi(): await asyncio.gather(*[say(r["m"], J["sesler"][r["k"]]["v"], r.get("p", J["sesler"][r["k"]]["p"]), r.get("h", J["sesler"][r["k"]]["h"]), f"{d}/{i}.mp3") for i, r in enumerate(J["replik"])])
asyncio.run(hepsi())
pcm = lambda *a: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *a, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def tayf(a):   # ortalama tayf zarfı (dB), kritik bant genişliğinde yumuşatılmış
    n = 4096; X = [np.abs(np.fft.rfft(a[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(a) - n, 1024)]; P = np.array([x for x in X if x.sum() > .15 * np.max([y.sum() for y in X])]).mean(0); f = np.fft.rfftfreq(n, 1 / SR); L = np.log(f + 60); g = np.linspace(L[0], L[-1], 90); return np.exp(g) - 60, np.array([10 * np.log10(np.average(P, weights=np.exp(-((L - q) / .13) ** 2)) + 1e-12) for q in g])
o = pcm("-i", "build/s1.mp4"); g_, HS = tayf(np.concatenate([o[int(1.68 * SR):int(2.35 * SR)], o[int(2.62 * SR):int(3.72 * SR)], o[int(6.1 * SR):int(6.85 * SR)]])); GU = tayf(o[int(.2 * SR):int(1.55 * SR)])[1]; HS = 10 * np.log10(np.maximum(10 ** (HS / 10) - 10 ** (GU / 10), 10 ** (HS / 10) * .08))   # Flow Sami'si, motor uğultusu çıkarılmış
def benzet(a):
    f, t = tayf(a); k = HS - t; b = (f > 90) & (f < 7000); k = np.clip(k - k[b].mean(), -11, 11); F = np.fft.rfft(a); q = np.fft.rfftfreq(len(a), 1 / SR); return np.fft.irfft(F * 10 ** (np.interp(q, f, np.where(f < 90, -8, np.where(f > 9000, -6, k))) / 20), len(a)).astype(np.float32)
for i, r in enumerate(J["replik"]):
    c = J["sesler"][r["k"]].get("catal", 0); a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{d}/{i}.mp3", *(["-af", F] if c else []), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    l = np.where(np.abs(a) > .012)[0]; a = a[max(0, l[0] - 500):l[-1] + 1500]; a = benzet(catalla(a, c)) if c else a; a = a / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)) * (.13 if c else .1); a.astype(np.float32).tofile(f"{d}/{i}.f32"); print(i, r["k"], round(len(a) / SR, 2), r["m"])
