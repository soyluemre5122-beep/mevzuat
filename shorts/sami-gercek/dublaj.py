"""Eldeki klipten yeni Sami skeci: python3 dublaj.py  (build/s1.mp4 -> marti-sami-2.mp4)"""
import asyncio, os, re, subprocess, sys
import certifi; certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts, numpy as np
SR = 48000; SRC = "build/s1.mp4"; sh = lambda *a: subprocess.run(a, check=True, capture_output=True).stdout
src = open("../seslendir.py").read(); exec("import numpy as np\n" + src[src.index("def catalla"):src.index("t = 0.0; parts")])
pcm = lambda *a: np.frombuffer(sh("ffmpeg", "-v", "error", *a, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"), np.float32).copy()
def perde(a):   # ortanca temel frekans
    r = []
    for i in range(0, len(a) - 2400, 1200):
        x = a[i:i + 2400] - a[i:i + 2400].mean()
        if np.sqrt((x ** 2).mean()) < .06: continue
        c = np.correlate(x, x, "full")[2399:]; k = np.argmax(c[SR // 400:SR // 65]) + SR // 400
        if c[k] > .35 * c[0]: r.append(SR / k)
    return np.median(r) if r else 0
org = pcm("-i", SRC, "-af", "highpass=f=70"); print("özgün Sami perdesi", perde(org[int(1.65 * SR):int(3.75 * SR)]), perde(org[int(6.05 * SR):int(6.9 * SR)]), "adam", perde(org[int(4.45 * SR):int(4.8 * SR)]))
F = "aresample=48000,asetrate=44600,aresample=48000,atempo=1.0762"
async def say(m, p, h, y): await edge_tts.Communicate(m, "tr-TR-AhmetNeural", rate=h, pitch=p).save(y)
def ses(ad, m, p, h, k):
    y = f"build/{ad}.mp3"; asyncio.run(say(m, p, h, y)); a = pcm("-i", y, *(["-af", F] if k else [])); l = np.where(np.abs(a) > .012)[0]; a = a[max(0, l[0] - 500):l[-1] + 1500]
    if k: a = catalla(a, k)
    a = a / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)) * .13; print(ad, round(len(a) / SR, 2), "sn, perde", perde(a)); return a
L1 = ses("l1", "Ne bakıyon la? Hiç mi martı görmedin?", "+18Hz", "+16%", .5); L2 = ses("l2", "Konuşanını görmedim abi.", "+22Hz", "+10%", 0); L3 = ses("l3", "Ben de dinleyenini görmedim!", "+10Hz", "+6%", .5)
# plan: (süre, kaynak zaman fonksiyonu, kırpma x,y,w,h)
d1, d2, d3 = len(L1) / SR, len(L2) / SR, len(L3) / SR; pp = lambda a, b, v: lambda t: a + (lambda u: u if u < 1 else 2 - u)((t * v / (b - a)) % 2) * (b - a); GEN = (0, 0, 720, 1280); YAK = (236, 120, 484, 860); DIP = (300, 150, 412, 732); ADM = (0, 190, 610, 1084)
P = [(d1 + .12, lambda t: 1.68 + t * (3.72 - 1.68) / d1, YAK), (d2 + .15, pp(4.42, 4.86, .8), ADM), (.55, lambda t: 5.25 + t * .7, YAK), (d3, lambda t: 6.08 + pp(0, .78, .95)(t), DIP), (1.15, lambda t: 6.95 + t * .9, DIP)]
fps = 24; raw = np.frombuffer(sh("ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"), np.uint8).reshape(-1, 1280, 720, 3); from PIL import Image
T = sum(p[0] for p in P); n = round(T * fps); ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "24", "-i", "-", "-vf", "unsharp=5:5:0.6:5:5:0", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "build/g2.mp4"], stdin=subprocess.PIPE)
for i in range(n):
    t = i / fps; b = 0
    for sure, f, k in P:
        if t < b + sure or k is P[-1][2] and sure == P[-1][0]: break
        b += sure
    q = np.clip(f(t - b) * 24, 0, len(raw) - 1.001); j = int(q); im = Image.fromarray(raw[round(q)]); z = 1 - .035 * (t - b) / sure; x, y, w, h = k; w2, h2 = w * z, h * z; ff.stdin.write(im.resize((1080, 1920), Image.LANCZOS, (x + (w - w2) / 2, y + (h - h2) / 2.6, x + (w + w2) / 2, y + (h - h2) / 2.6 + h2)).tobytes())
ff.stdin.close(); ff.wait()
N = int(T * SR); m = np.zeros(N + SR); o = org[int(.12 * SR):int(1.6 * SR)]; c = int(.25 * SR); e = np.ones(len(o)); e[:c] = np.linspace(0, 1, c); e[-c:] = np.linspace(1, 0, c); i = -c
while i < N: a, b2 = max(0, i), min(len(m), i + len(o)); m[a:b2] += (o * e)[a - i:b2 - i] * .4; i += len(o) - c
yer = [0, P[0][0], sum(p[0] for p in P[:3])]
for a, t in zip((L1, L2, L3), yer): s = int((t + .02) * SR); m[s:s + len(a)] += a
m[:N].astype(np.float32).tofile("build/s2.f32")
sh("ffmpeg", "-y", "-v", "error", "-i", "build/g2.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "build/s2.f32", "-af", "aecho=0.9:0.5:22:0.12,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,pan=stereo|c0=c0|c1=c0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "marti-sami-2.mp4"); print("bitti", round(T, 2))
