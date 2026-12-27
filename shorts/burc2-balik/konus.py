"""Metni tek akışta okutur, bölüm aralarını ayarlar: build/konus.f32 + build/zaman2.json"""
import asyncio, json, os, subprocess
import certifi; certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts, numpy as np
SR = 48000; M = json.load(open("metin.json")); L = [q["s"] for q in M["satir"]]
async def al():
    W = []; c = edge_tts.Communicate(" ".join(L), M["ses"], rate="+1%", boundary="WordBoundary")
    with open("build/tek.mp3", "wb") as f:
        async for x in c.stream():
            if x["type"] == "audio": f.write(x["data"])
            else: W.append((x["offset"] / 1e7, (x["offset"] + x["duration"]) / 1e7, x["text"]))
    return W
W = asyncio.run(al()); n = [len(s.split()) for s in L]; print(len(W), sum(n)); assert len(W) == sum(n), W
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "build/tek.mp3", "-af", "highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=0.12:ratio=2.5:attack=8:release=140", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy(); x /= np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) / .12
k = np.cumsum([0] + n); P = [(W[k[i]][0], W[k[i + 1] - 1][1]) for i in range(len(L))]; e = np.convolve(np.abs(x), np.ones(960) / 960, "same"); kes = [0]
for i in range(len(L) - 1): a, b = int((P[i][1] - .1) * SR), int((P[i + 1][0] + .08) * SR); s = np.where(e[a:b] < .006)[0]; kes.append(a + (int(s.mean()) if len(s) else (b - a) // 2))
kes.append(len(x)); ek = [.35, .15, .55, .5, .5, .55, .25]; o = np.zeros(int(.6 * SR)); Z = []   # bölümden önce eklenen es
for i in range(len(L)):
    p = x[kes[i]:kes[i + 1]].copy(); f = 300; p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f); o = np.concatenate([o, np.zeros(int(ek[i] * SR)) if i else [], p]); t0 = (len(o) - len(p)) / SR - kes[i] / SR; Z.append([round(P[i][0] + t0, 2), round(P[i][1] + t0, 2)])
Z[0][0] = .35; T = round(Z[-1][1] + 3.0, 1); o = np.concatenate([o, np.zeros(SR * 6)])[:int(T * SR)]; o.astype(np.float32).tofile("build/konus.f32"); B = [[a, round((Z[i + 1][0] - .12) if i + 1 < len(Z) else T, 2)] for i, (a, b) in enumerate(Z)]; json.dump({"z": B, "T": T}, open("build/zaman2.json", "w")); json.dump({"sure": T, "sahneler": []}, open("build/zaman.json", "w")); print(Z, "T", T)
