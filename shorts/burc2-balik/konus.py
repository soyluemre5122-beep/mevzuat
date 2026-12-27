"""Yeni nesil çok dilli seslerle Balık metni: build/v_<ad>.f32"""
import asyncio, os, subprocess, json
import certifi; certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts, numpy as np
SR = 48000; L = [q["s"] for q in json.load(open("metin.json"))["satir"]]
async def main():
    V = [v["ShortName"] for v in await edge_tts.list_voices() if "Multilingual" in v["ShortName"]]; print(V)
    S = [s for s in ["en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural", "en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural"] if s in V]
    async def al(s, i, m):
        for _ in range(3):
            try: await edge_tts.Communicate(m, s, rate="-9%", pitch="-3Hz").save(f"build/{s.split('-')[2][:6]}{i}.mp3"); return
            except Exception as e: h = e
        print("olmadı", s, i, h)
    await asyncio.gather(*[al(s, i, m) for s in S for i, m in enumerate(L)]); return S
S = asyncio.run(main()); R = {}
for s in S:
    a = s.split("-")[2][:6]; o = []
    for i in range(len(L)):
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"build/{a}{i}.mp3", "-af", "highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=0.12:ratio=2.5:attack=8:release=140", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); l = np.where(np.abs(x) > .01)[0]; x = x[max(0, l[0] - 600):l[-1] + 3000]; o.append(x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * .12)
    R[a] = o; print(a, [round(len(x) / SR, 2) for x in o])
np.save("build/konus.npy", R, allow_pickle=True)
t = .35; Z = []
for i in range(len(L)): d = max(len(R[a][i]) for a in R) / SR; Z.append([round(t, 2), round(t + d + .55, 2)]); t += d + .8
json.dump({"z": Z, "T": round(t + 1.0, 1)}, open("build/zaman2.json", "w")); json.dump({"sure": round(t + 1.0, 1), "sahneler": []}, open("build/zaman.json", "w")); print(Z, t + 1)
