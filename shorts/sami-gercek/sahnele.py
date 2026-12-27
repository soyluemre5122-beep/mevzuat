"""Kesilmiş Sami'yi görüşme odasına koyar. python3 sahnele.py <skeç.json> <npm klasörü> [t1,t2 -> deneme.png]"""
import json, subprocess, sys, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
J = json.load(open(sys.argv[1])); K = sys.argv[2]; SR = 48000; fps = 24; W, H = 1080, 1920; rng = np.random.default_rng(2)
s = open(K + "/hdr.py").read(); exec("import numpy as np, cv2\n" + s[s.index("def persp"):s.index("for n in [")])
# gaga açıklığı (elle ölçüldü)
A = dict(zip(range(40, 93), [.3,.1,.2,.8,.7,.4,.05,.05,.4,.7,.6,.4,.3,.05,.1,.1,.2,.1,.1,.4,.6,1,.9,.3,.05,.05,.3,.4,.4,.4,.4,.4,.9,.9,.5,0,.05,.3,.4,.6,.5,.4,.3,.1,.2,.5,.7,.5,.3,0,0,0,0]))
def eslestir(a, n):   # ses şiddetine göre en uygun kare yolu (Viterbi)
    k = SR // fps; e = np.array([np.sqrt(np.mean(a[i * k:(i + 1) * k] ** 2)) if i * k < len(a) else 0 for i in range(n)]); e = np.clip(e / (np.percentile(e[e > 0], 88) + 1e-9), 0, 1) ** .8
    f = list(A); o = np.array(list(A.values())); m = len(f); D = 3.5 * (o - e[0]) ** 2; P = []; ad = {1: 0, 0: .1, -1: .03, 2: .05, -2: .08, 3: .22, -3: .25}
    for t in range(1, n):
        C = np.full((m, len(ad)), 1e9)
        for q, (d, c) in enumerate(ad.items()): i = np.arange(m) - d; g = (i >= 0) & (i < m); C[g, q] = D[i[g]] + c
        b = C.argmin(1); P.append(np.arange(m) - np.array(list(ad))[b]); D = C.min(1) + 3.5 * (o - e[t]) ** 2
    y = [int(D.argmin())]
    for p in P[::-1]: y.append(int(p[y[-1]]))
    return [f[i] for i in y[::-1]]
# zaman çizelgesi
R = []; t = .06
for i, r in enumerate(J["replik"]): a = np.fromfile(f"build/{J['ad']}/{i}.f32", np.float32); d = len(a) / SR; R.append({**r, "a": t, "d": d, "b": t + d + r["ara"], "ses": a}); t += d + r["ara"]
T = t; N = round(T * fps); kare = np.zeros(N, int); pin = lambda lo, hi, x: int(round(lo + abs((x % (2 * (hi - lo))) - (hi - lo)) * -1 + (hi - lo)))
for q, r in enumerate(R):
    i0, i1 = round(r["a"] * fps), min(N, round(r["b"] * fps)); 
    if q == 0: i0 = 0
    if r["k"] == "S": n = min(i1 - i0, int(r["d"] * fps) + 2); kare[i0:i0 + n] = eslestir(r["ses"], n); kare[i0 + n:i1] = [min(192, 169 + int(j * .6)) for j in range(i1 - i0 - n)]
    else: kare[i0:i1] = [pin(96, 138, 8 * q + j * .55) for j in range(i1 - i0)]
# arka plan + masa
e = np.load(K + "/hdr/lobby.npy"); e = np.minimum(np.nan_to_num(e), 4.0); e = np.hstack([e] * 1); bgl = persp(e, 300, 3, 50, W // 4 + 60, H // 4 + 60); bgl = cv2.GaussianBlur(np.clip(bgl, 0, None), (0, 0), 4.2); bgl = cv2.resize(bgl, (W + 240, H + 240), interpolation=cv2.INTER_LINEAR); bgl = bgl / np.percentile(bgl, 60) * .36; BG = np.clip(bgl / (1 + bgl * .3), 0, 1) ** (1 / 2.2) * 255
fn = lambda p, w="Bold": ImageFont.truetype([f for f in subprocess.run(["fc-match", "-f", "%{file}", f"Inter:{w}"], capture_output=True, text=True).stdout.split("\n") if f][0], p)
def cv():
    im = Image.new("RGB", (900, 1240), (250, 249, 245)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 150), fill=(38, 58, 92)); d.text((50, 38), "ÖZGEÇMİŞ", font=fn(76, "Black"), fill="white"); ref = Image.open("build/sami-ref.jpg").convert("RGB").crop((262, 215, 498, 520)).resize((250, 323)); im.paste(ref, (600, 190)); d.rectangle((600, 190, 850, 513), outline=(38, 58, 92), width=5)
    y = 195
    for a, b in [("AD SOYAD", "Martı Sami"), ("DOĞUM YERİ", "Karaköy İskelesi"), ("DENEYİM", "20 yıl, Kadıköy-Eminönü\nsimit takibi"), ("YABANCI DİL", "Gak (ileri seviye)"), ("HOBİLER", "Dik dik bakmak"), ("REFERANS", "Yok. Gerek de yok.")]: d.text((50, y), a, font=fn(32, "Bold"), fill=(150, 60, 40)); d.multiline_text((50, y + 40), b, font=fn(52, "SemiBold"), fill=(35, 35, 40), spacing=8); y += 172 + 62 * b.count("\n")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
CV = cv(); MY = 1335
def ahsap(w, h):
    n = cv2.resize(rng.standard_normal((h // 3, 26)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) if False else cv2.resize(rng.standard_normal((90, 12)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); g = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=.8); g /= g.std(); q = np.sin(np.linspace(0, 60, h)[:, None] + n * 1.5) * .35 + g * .5; return np.clip(np.array([52, 84, 128], np.float32) * (1 + .13 * q[..., None]), 0, 255).astype(np.float32)
def masa():
    w, h = 1600, 1200; t = ahsap(w, h); k = np.zeros_like(t); a = np.zeros((h, w), np.float32)
    def koy(im, x, y, g, ac):
        s_ = g / im.shape[1]; M = np.array([[s_ * np.cos(ac), -s_ * np.sin(ac), x], [s_ * np.sin(ac), s_ * np.cos(ac), y]], np.float32); m = cv2.warpAffine(np.ones(im.shape[:2], np.float32), M, (w, h), flags=cv2.INTER_AREA); golge = cv2.GaussianBlur(np.roll(m, (10, 9), (0, 1)), (0, 0), 11); t[:] = t * (1 - .5 * golge[..., None]); t[:] = t * (1 - m[..., None]) + cv2.warpAffine(im.astype(np.float32), M, (w, h), flags=cv2.INTER_AREA) * m[..., None] * .93
    bos = np.full((1240, 900, 3), 246, np.uint8); [cv2.line(bos, (80, 160 + i * 80), (820 - (i % 3) * 120, 160 + i * 80), (170, 165, 160), 10) for i in range(12)]; koy(bos, 960, 230, 430, .2); koy(CV, 440, 170, 560, -.06); kal = np.zeros((24, 420, 3), np.uint8); kal[:] = (60, 30, 20); kal[4:9] = (170, 130, 110); koy(kal, 1070, 940, 330, -.55)
    P = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[90, 0], [W - 90, 0], [W + 620, H - MY + 330], [-620, H - MY + 330]])); m = cv2.warpPerspective(t, P, (W, H - MY), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT); r = cv2.GaussianBlur(BG[MY - 560:MY + 25, 120:120 + W][::-1], (0, 0), 22)[:H - MY]; f = np.linspace(.26, .05, H - MY)[:, None, None]; return m * (1 - f) + r * f
MS = masa(); M0 = {}
def sami(i):
    if i not in M0:
        z = cv2.imread(f"{K}/mk/{i:03d}.png", -1).astype(np.float32); a = z[:400, :, 3] / 255; og = [cv2.imread(f"{K}/mk/{j:03d}.png", -1)[:400, :, 3] for j in range(max(40, i - 12), min(192, i + 12) + 1, 3) if os.path.exists(f"{K}/mk/{j:03d}.png")]; a = np.minimum(a, cv2.dilate(np.median(og, 0).astype(np.float32) / 255, np.ones((11, 11)))); a = cv2.erode(a, np.ones((3, 3))) * .6 + a * .4; a = np.clip((a - .06) / .9, 0, 1); q = 2.3; c = cv2.resize(z[:400, :, :3], None, fx=q, fy=q, interpolation=cv2.INTER_LANCZOS4); a = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_CUBIC); M0[i] = (np.clip(c, 0, 255), np.clip(a, 0, 1)[..., None])
    return M0[i]
YAKIN = {1: 1.0, 3: 1.32, 5: 1.12, 7: 1.36, 9: 1.2}
def ciz(n):
    t = n / fps; q = max([i for i, r in enumerate(R) if t >= r["a"]] or [0]); r = R[q]; hx = 7 * np.sin(t * 1.3) + 4 * np.sin(t * 2.9 + 1); hy = 6 * np.sin(t * 1.7 + 2) + 3 * np.sin(t * 3.7)
    if q == 2 and t > r["a"] + .25:   # özgeçmişe bakış
        u = (t - r["a"]) / (r["b"] - r["a"]); z = 1.12 + .1 * u; b = np.full((H, W, 3), 0, np.float32) + ahsap_[:H, :W]; M = cv2.getRotationMatrix2D((450, 620), 2.2, z * 1.0); M[0, 2] += W / 2 - 450 + hx; M[1, 2] += H / 2 - 620 + hy - 60 * u + 20; m = cv2.warpAffine(np.ones(CV.shape[:2], np.float32), M, (W, H), flags=cv2.INTER_LINEAR); g = cv2.GaussianBlur(np.roll(m, (24, 20), (0, 1)), (0, 0), 22)[..., None]; b = b * (1 - .5 * g); b = b * (1 - m[..., None]) + cv2.warpAffine(CV.astype(np.float32), M, (W, H), flags=cv2.INTER_AREA) * m[..., None] * .95; isik = 1.06 - .22 * np.hypot((np.arange(W) - 380) / W, (np.arange(H)[:, None] - 500) / H)[..., None]; c = b * isik
    else:
        px, py = int(120 + hx * .7), int(120 + hy * .7); c = BG[py:py + H, px:px + W].copy(); s_, a = sami(int(kare[n])); y0, x0 = 470, 78; h = min(MY + 20 - y0, s_.shape[0]); w = min(W - x0, s_.shape[1]); yer = c[y0:y0 + h, x0:x0 + w]; al = a[:h, :w]; sar = cv2.GaussianBlur(yer, (0, 0), 25); ken = np.clip(1 - cv2.GaussianBlur(al, (0, 0), 9)[..., None], 0, 1); on = s_[:h, :w] * np.array([.95, .985, 1.02]); on = on * (1 - .28 * ken) + sar * .28 * ken; c[y0:y0 + h, x0:x0 + w] = yer * (1 - al) + on * al
        gol = np.exp(-((np.arange(W) - 560) / 330.) ** 2)[None, :, None] * np.exp(-np.arange(H - MY) / 55.)[:, None, None] * .55; c[MY:] = MS * (1 - gol); c[MY - 3:MY + 3] = c[MY - 3:MY + 3] * .45 + 70
    z = 1.03 if q % 2 == 0 else YAKIN[q]; ilk = r["a"] if q else 0; sur = r["b"] - ilk; u = (t - ilk) / sur; z *= 1 + .035 * u; cx, cy = 480, 830
    if q == 9: z = 1.06 + .34 * np.clip((t - r["a"] - r["d"] * .30) / .22, 0, 1) + .12 * np.clip((t - r["a"] - r["d"]) / 1.4, 0, 1)
    if q == 2 and t > r["a"] + .25: z = 1.0; cx, cy = W / 2, H / 2
    k = (z - 1) / .45; ox, oy = np.clip(cx + (W / 2 - cx) * (1 - min(1, k * 1.6)) + hx * .5, W / 2 / z, W - W / 2 / z), np.clip(cy + (H / 2 - cy) * (1 - min(1, k * 1.6)) + hy * .5, H / 2 / z, H - H / 2 / z); M = np.array([[z, 0, W / 2 - ox * z], [0, z, H / 2 - oy * z]], np.float32); c = cv2.warpAffine(c.astype(np.float32), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    g = cv2.resize(np.random.default_rng(n).standard_normal((H // 2, W // 2)).astype(np.float32), (W, H)); return np.clip(c + g[..., None] * 3.2, 0, 255).astype(np.uint8)
ahsap_ = ahsap(W, H)
if __name__ == "__main__":
    print("süre", round(T, 2), "kare", N, [(i, round(r["a"], 2)) for i, r in enumerate(R)])
    if len(sys.argv) > 3: cv2.imwrite("build/deneme.png", np.hstack([cv2.resize(ciz(min(N - 1, int(float(x) * fps))), (360, 640), interpolation=cv2.INTER_AREA) for x in sys.argv[3].split(",")])); sys.exit()
    from multiprocessing import Pool
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", f"build/{J['ad']}.mp4"], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for c in p.imap(ciz, range(N), chunksize=6): ff.stdin.write(c.tobytes())
    ff.stdin.close(); ff.wait()
    m = np.zeros(int(T * SR)); x = np.arange(len(m)) / SR; h = rng.standard_normal(len(m)); F = np.fft.rfft(h); f = np.fft.rfftfreq(len(m), 1 / SR); m += np.fft.irfft(F / (1 + (f / 260) ** 2) * (f > 60), len(m)) * .02
    for r in R: i = int(r["a"] * SR); m[i:i + len(r["ses"])] += r["ses"][:len(m) - i]
    m.astype(np.float32).tofile("build/m.f32"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"build/{J['ad']}.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "build/m.f32", "-af", "aecho=0.9:0.6:28|47:0.16|0.09,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,pan=stereo|c0=c0|c1=c0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"marti-sami-{J['ad']}.mp4"], check=True); print("bitti")
