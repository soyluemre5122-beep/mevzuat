"""senaryo.json -> build/ses.wav + build/zaman.json (kelime zamanlarıyla).  Kullanım: python3 seslendir.py <bölüm klasörü>"""
import asyncio, json, os, subprocess, sys
import certifi
if os.environ.get("SSL_CERT_FILE"):
    certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts
import numpy as np

SR = 48000
ep = sys.argv[1]; out = os.path.join(ep, "build"); os.makedirs(out, exist_ok=True)
sc = json.load(open(os.path.join(ep, "senaryo.json")))

async def say(text, path, s={}):
    words = []
    c = edge_tts.Communicate(text, s.get("ses", sc["ses"]), rate=s.get("hiz", sc["hiz"]), pitch=s.get("perde", "+0Hz"), boundary="WordBoundary")
    with open(path, "wb") as f:
        async for x in c.stream():
            if x["type"] == "audio": f.write(x["data"])
            else: words.append([x["offset"] / 1e7, (x["offset"] + x["duration"]) / 1e7, x["text"]])
    return words

def catalla(a, k):   # çatallı/boğuk ses: titrek alt-perde + doygunluk + nefes hışırtısı (k: 0-1)
    n = len(a); rng = np.random.default_rng(5); x = np.arange(n) / SR
    j = np.interp(x, np.arange(0, x[-1] + .1, .03), rng.standard_normal(len(np.arange(0, x[-1] + .1, .03))))   # düzensizlik
    ph = 2 * np.pi * np.cumsum(47 + 9 * j) / SR; m = (.5 + .5 * np.sin(ph)) ** 1.6
    env = np.convolve(np.abs(a), np.ones(960) / 960, "same"); h = rng.standard_normal(n); h = h - np.convolve(h, np.ones(9) / 9, "same")
    y = np.tanh(a * 5.5) / 3.2; y = y * (1 - .62 * k * m) + h * env * .16 * k
    return (y * np.sqrt(np.mean(a ** 2) / np.mean(y ** 2))).astype(np.float32)

t = 0.0; parts = []; scenes = []
for s in sc["sahneler"]:
    p = os.path.join(out, s["id"] + ".mp3")
    w = asyncio.run(say(s["metin"], p, s))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, *(["-af", s["filtre"]] if "filtre" in s else []), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    # baş/son sessizliği kırp
    loud = np.where(np.abs(a) > 0.012)[0]; i0 = max(0, loud[0] - 900); i1 = min(len(a), loud[-1] + 1800)
    a = a[i0:i1].copy(); off = i0 / SR
    if s.get("catal"): a = catalla(a, s["catal"])
    tok = s["metin"].split()
    assert len(tok) == len(w), (tok, w)
    words = [{"k": k, "a": round(t + max(0, x[0] - off), 3), "b": round(t + x[1] - off, 3)} for k, x in zip(tok, w)]
    d = len(a) / SR + s["ara"]
    scenes.append({"id": s["id"], "a": round(t, 3), "b": round(t + d, 3), "kelimeler": words})
    parts += [a, np.zeros(int(s["ara"] * SR), np.float32)]
    t += d
v = np.concatenate(parts)
v.tofile(os.path.join(out, "ses.f32"))
json.dump({"sure": round(len(v) / SR, 3), "sahneler": scenes}, open(os.path.join(out, "zaman.json"), "w"), ensure_ascii=False, indent=1)
print("süre", len(v) / SR)
for s in scenes: print(s["id"], s["a"], s["b"])
